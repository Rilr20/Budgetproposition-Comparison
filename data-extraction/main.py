import re
from datetime import datetime
import json
import os
from PyPDF2 import PdfWriter, PdfReader
import pdfplumber

def current_Time(string):
    """
    prints current time
    """
    now = datetime.now()
    current_time = now.strftime("%H:%M:%S")
    print("{} Time = {}".format(string, current_time))

def create_json(matches, end):
    """
    
    """
    nodes = []
    i = 0
    for match in matches:
        if i >= end-1:
            node = {
                "id": 0,
                "title": match[0][3],
                "value": match[0][6]
            }
            nodes.append(node)
            break
        row_number = match[0][0].split(" ")
        node = {
            "id": row_number[0],
            "title": match[0][0],
            "value": match[0][2]
        }
        nodes.append(node)
        i+=1
    return nodes

def get_table(filename):
    match_data = []
    pdf_writer = PdfWriter()

    pdf_reader = PdfReader("budget/" + filename)
    for index, page in enumerate(pdf_reader.pages): 
        print(index)

        text = page.extract_text()

        if re.search(PATTERN, text):
            match_data.append(index)
    print(match_data)

    print("time to create pdf")

    with open("budget/" + filename, "rb") as pdf_file:
        pdf_reader = PdfReader(pdf_file)

        for page_number in match_data:

            page = pdf_reader.pages[page_number]

            pdf_writer.add_page(page)

        output_file = f"revision/revision_{filename}"

    with open(output_file, "wb") as output_pdf:
        pdf_writer.write(output_pdf)

    current_Time("End")

def get_expenditure_data(filename):
    path = f"revision/revision_{filename}"
    match_data = []

    with pdfplumber.open(path) as pdf:
        for page in pdf.pages: 
            previous_matched = False
            previous_text = ""
            text = page.extract_text_lines(x_tolerance=1)

            for tex in text:
                is_bold = False
                matches = re.findall(REGEX, tex["text"])
                if "bold" in tex["chars"][0]['fontname'].lower():
                    is_bold = True

                if len(matches) != 0:
                    match_data.append((matches, is_bold))
                    matches = []
                else:
                    previous_matched = True
                    previous_text = tex["text"]

                if previous_matched and len(matches) == 0:
                    fulltext = previous_text + tex["text"]
                    # SHORTREGEX = "^"
                    matches = re.findall(REGEX,fulltext)
                    
    row_number = ""
    index=""
    for idx, match in enumerate(match_data):
        if match[0][0][3] == 'Tabell' and match[0][0][4]  == "2.2" or match[0][0][4]  == "2.1":

            index = idx
            break

    json_structure = {}
    parents = []

    for i, (text, is_bold) in enumerate(match_data):
        if i == index:
            break

        if i == 0:
            node = {
                'id': i+1,
                'name': f'{text[0][3]} {text[0][4]} {text[0][5]} {text[0][6]}',
                'child': []
            }
            json_structure = node
            parents.append(node)
            continue

        node = {
            'id': i+1,
            'name': text[0][0],
            'value': text[0][2],
            'is_bold': is_bold
        }

        # Previous item was non-bold: go up one level
        if i > 1 and not match_data[i-1][1] and len(parents) > 1:
            parents.pop()

        # Add to current parent
        parents[-1]['child'].append(node)

        # Bold items can become parents
        if is_bold:
            node['child'] = []
            parents.append(node)

    start_index = path.find('/') + 1
    end_index = path.rfind('.')
    if not os.path.exists("json/" + path[start_index:end_index] + ".json"):
        f = open("json/" + path[start_index:end_index] + ".json", "x")
    else:
        f = open("json/" + path[start_index:end_index] + ".json", "w")
    f.write(json.dumps(json_structure, indent=2, ensure_ascii=False))
    f.close()



pattern1 = "^([0-9]+[-–]?[0-9]* ?[A-ö][^\d]+\n?([0-9]{4}(?:–\n?[0-9]{4})?)?) (-?[0-9 ]+$)"
pattern2 = "^(S[a-ö ]+|T[a-ö ]+|O[a-ö ]+)[A-ö ]+([0-9]\.[0-9])?([A-ö ]+)?([0-9 ]+)$"

REGEX = f'{pattern1}|{pattern2}'


PATTERN = r"(?i)prop\.(?: |  )\d{4}\/\d{2}:1(?: |  )Bilaga(?: |  )1"
"""
    "budgetpropositionen-for-2017.pdf", "budgetpropositionen-for-2018.pdf", "budgetpropositionen-for-2019.pdf", "budgetpropositionen-for-2020.pdf",
"""
FILES = [
    "budgetpropositionen-for-2021.pdf",
    "budgetpropositionen-for-2022.pdf",
    "budgetpropositionen-for-2023.pdf",
    "budgetpropositionen-for-2024.pdf",
    "budgetpropositionen-for-2025.pdf",
    "budgetpropositionen-for-2026.pdf",
    "budgetpropositionen-for-2027.pdf"
]
current_Time("Start")
for file in FILES:
    get_table(file)
current_Time("End")
for file in FILES:
    get_expenditure_data(file)
current_Time("End")

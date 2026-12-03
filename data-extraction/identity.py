import json
import secrets
from src.helper import generate_id, load_json, save_json
used_ids = set()

fileNames = [
    "./json/revision_budgetpropositionen-for-2021.json",
    "./json/revision_budgetpropositionen-for-2022.json",
    "./json/revision_budgetpropositionen-for-2023.json",
    "./json/revision_budgetpropositionen-for-2024.json",
    "./json/revision_budgetpropositionen-for-2025.json",
    "./json/revision_budgetpropositionen-for-2026.json",
    "./json/revision_budgetpropositionen-for-2027.json"
]

json1 = load_json(fileNames[0])
json2 = load_json(fileNames[1])
json3 = load_json(fileNames[2])
json4 = load_json(fileNames[3])
json5 = load_json(fileNames[4])
json6 = load_json(fileNames[5])
json7 = load_json(fileNames[6])

jsonlist = [
    (json2, fileNames[1]),
    (json3, fileNames[2]),
    (json4, fileNames[3]),
    (json5, fileNames[4]),
    (json6, fileNames[5]),
    (json7, fileNames[6])
]

look_up_table = {}

def find_all( item):
    identifier = generate_id(used_ids)
    item["identifier"] = identifier
    look_up_table[item["name"]] = identifier
    for child in item.get("child", []):
        find_all(child)
    
def get_lut(item):
    look_up_table[(int(item["id"]), item["name"])] = item["identifier"]
    used_ids.add(item["identifier"])
    for child in item.get("child", []):
        get_lut(child)
    
def create_matches(lut, item, jsonname):
    """
    """
    if not item:
        return
    if item["name"] in lut:
        item["identifier"] = lut[item["name"]]
    else: 
        missing_pieces["items"].append(
            {
                "id": item["id"],
                "item": item["name"],
                "file":  jsonname,
            }
        )

    for child in item.get("child", []):
        create_matches(lut, child,jsonname)        

def create_matches_ps(lut, ps):
    """
    item är proper_structure
    jag loopar igenom proper_structure
    och då kallar jag på create_match den går in i varje fil och sätter en ny unik lut som genereras här och sparas i setet men enskilda koden skickas in i create match
    """
    # print(item[0]["titles"])
    # if not item:
    #     return
    items = ps["items"]
    for item in items:
        first = item["titles"][0]
        print(first["title"])
        key = (int(first["id"]), first["title"])

        if first["file"] == fileNames[0] and key in lut:
            lutcode = lut[key]
            print(f"Found code: {lutcode}")
            item["true_title"] = lutcode
        else:
            lutcode = generate_id(used_ids)
            item["true_title"] = lutcode

        for occurance in item["titles"]:
            create_match(lutcode, occurance, occurance["file"])
        
        
        
        
def create_match(lutcode, item, json_path):
    """
    skickar in lut-koden, och namnet på item, går igenom 1 jsonfil sätter den och går hem
    """
    json_data =  next(
        (j for j, filename in jsonlist if filename == json_path),
        None
    )
    
    if not json_data:
        return
    
    def find_match(data):
        if int(data["id"]) == int(item["id"]) and data["name"] == item["title"]:
            data["identifier"] = lutcode
            return True
        
        for child in data.get("child", []):
            if find_match(child):
                return True
        return False

    return find_match(json_data)


# find_all(json1)
# print(look_up_table)
# save_json("./json/revision_budgetpropositionen-for-2021.json",json1)

# missing_pieces = {"items": []}

# for jayson in jsonlist:
#     create_matches(look_up_table, jayson[0], jayson[1])

# for jayson in jsonlist:
#     save_json(jayson[1], jayson[0])
 
# save_json("./json/missing_pieces.json", missing_pieces)

get_lut(json1)

ps = load_json("./json/proper_structure.json") 

create_matches_ps(look_up_table, ps)

print(ps)

for jayson in jsonlist:
    save_json(jayson[1], jayson[0])
save_json("./json/proper_structure.json",ps)
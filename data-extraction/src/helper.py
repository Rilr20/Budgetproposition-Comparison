import json
import secrets
import string

CHARS = string.digits  +  string.ascii_letters

def generate_id(used_ids,length=5):
    while True:
        identifier = ''.join(
            secrets.choice(CHARS) for _ in range(length)
        )
        if identifier not in used_ids:
            used_ids.add(identifier)
            return identifier

def load_json(filename):
    with open(filename, "r", encoding="utf-8") as f:
        return json.load(f)
def save_json(filename, jsondata):
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(jsondata, file, indent=2, ensure_ascii=False) 
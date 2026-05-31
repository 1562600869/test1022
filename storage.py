import json
import os

DATA_PATH = os.path.join(os.path.expanduser("~"), ".boba_shop.json")

_EMPTY_DATA = {
    "ingredients": {},
    "recipes": {},
    "sales": [],
}


def load():
    if not os.path.exists(DATA_PATH):
        save(_EMPTY_DATA)
        return _EMPTY_DATA
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def save(data):
    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

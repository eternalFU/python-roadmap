import json
import os

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),"data.json")
def load():
    try:
        with open(DATA_FILE,encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        print("文件不存在")
        return []
    except json.JSONDecodeError:
        print("文件损坏")
        return []

def save(records):
    with open(DATA_FILE,"w",encoding="utf-8") as f:
        json.dump(records,f,ensure_ascii=False,indent=2)
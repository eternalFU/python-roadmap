import json

DATA_FILE = "data.json"

def read_file():
    try:
        with open(DATA_FILE,encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        print("文件不存在")
        return []
    return data if isinstance(data,list) else []

def save_file(text):
    with open(DATA_FILE,"w",encoding="utf-8") as f:
        json.dump(text,f,ensure_ascii=False,indent=2)
import json
from json import JSONDecodeError

data_file = "data.json"
def load():
    try:
        with open(data_file,encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        print("文件不存在，已创建新文件")
        return []
    except JSONDecodeError:
        print("文件空白或损坏")
        return []

def save(records):
    with open(data_file,"w",encoding="utf-8") as f:
        json.dump(records,f,ensure_ascii=False,indent=2)
from fastapi import FastAPI, HTTPException
from models import RecordIn
from storage import save,load

app = FastAPI()

@app.get("/records")
def get_records():
    return load()

@app.post("/records")
def post_records(records:RecordIn):
    all_records = load()
    try:
        all_records.append(records.model_dump())
        save(all_records)
    except TypeError:
        status = False
        print("格式错误")
    else:
        status = True
        return 201,f'"ok":{status},"count":{len(all_records)}'

@app.get("/records/total")
def total():
    return sum(x["amount"] for x in load())

@app.delete("/records/{index}")
def delete_records(index:int):
    records = load()
    if index < 0 or index >=len(records):
        raise HTTPException(status_code=404,detail="下标超出范围")
    else:
        del records[index]
        save(records)
    return 200,'"ok":true'

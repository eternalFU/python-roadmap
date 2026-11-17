from fastapi import FastAPI, Query, HTTPException
from models import RecordIn, RecordPatch
from storage import load, save

app = FastAPI()
records = load()

@app.get("/records")
def list_records(
    limit:int = Query(10,ge=1,le=100),
    offset:int = Query(0,ge=0),
    q:str|None = None
):
    items = records
    if q:
        items = [r for r in items if q in r["note"]]
    return {
        "total":len(items),"items":items[offset:offset+limit]
    }

@app.get("/records/{index}")
def get_index(index:int):
    if index<0 or index>=len(records):
        raise HTTPException(status_code=404,detail="下标超出范围")
    return records[index]

@app.post("/records",status_code=201)
def post_record(record:RecordIn):
    records.append(record.model_dump())
    save(records)
    return {"ok":True,"count":len(records)}

@app.put("/records/{index}")
def put_record(record:RecordIn,index:int):
    if index < 0 or index >= len(records):
        raise HTTPException(status_code=404, detail="下标超出范围")
    else:
        records[index] = record.model_dump()
        save(records)
    return records[index]

@app.patch("/records/{index}")
def patch_record(record:RecordPatch,index:int):
    if index < 0 or index >= len(records):
        raise HTTPException(status_code=404, detail="下标超出范围")
    else:
        records[index].update(record.model_dump(exclude_unset=True))
        save(records)
    return records[index]

@app.delete("/records/{index}",status_code=204)
def delete_record(index:int):
    if index < 0 or index >= len(records):
        raise HTTPException(status_code=404, detail="下标超出范围")
    else:
        records.pop(index)
        save(records)
        return None
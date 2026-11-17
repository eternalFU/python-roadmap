from fastapi import FastAPI, HTTPException, Query
from models import RecordIn ,RecordPatch, RecordBulkIn
from db import connect, init_db

init_db()
app = FastAPI()

@app.get("/records")
def list_record(
    limit : int = Query(10,ge=1,le=100),
    offset : int = Query(0,ge=0),
    q : str|None = None,
    category_id : int|None = None
):
    where, params = [], []
    if q:
        where.append("note LIKE ?")
        params.append(f"%{q}%")
    if category_id is not None:
        where.append("category_id = ?")
        params.append(category_id)
    where_sql = ("WHERE " + " AND ".join(where)) if where else ""
    with connect() as conn:
        cur = conn.execute(f"SELECT * FROM records {where_sql} ORDER BY id LIMIT ? OFFSET ?",tuple(params+[limit,offset]))
        result = cur.fetchall()
        total = conn.execute(f"SELECT COUNT(*) FROM records {where_sql}",tuple(params)).fetchone()[0]
    return {"total":total,"items":[dict(r) for r in result]}

@app.get("/records/{record_id}")
def get_record(record_id:int):
    with connect() as conn:
        cur = conn.execute("SELECT * FROM records WHERE id = ?",(record_id,))
        row = cur.fetchone()
        if row is None:
            raise HTTPException(status_code=404,detail="查不到对应数据")
    return dict(row)

@app.get("/stats/by-category")
def stats_by_category():
    with connect() as conn:
        rows = conn.execute("""
            SELECT COALESCE(c.name,'未分类') AS category,COUNT(*) AS n,COALESCE(SUM(r.amount),0) AS total
            FROM records r LEFT JOIN categories c ON r.category_id = c.id
            WHERE r.amount < 0 GROUP BY c.name ORDER BY total
        """).fetchall()
    return {"items": [dict(r) for r in rows]}

@app.get("/stats/summary")
def get_summary():
    with connect() as conn:
        cur = conn.execute("""
            SELECT COALESCE(SUM(CASE WHEN amount > 0 THEN amount ELSE 0 END),0) AS income,
            COALESCE(SUM(CASE WHEN amount < 0 THEN amount ELSE 0 END),0) AS expense
            FROM records""")
        rows = cur.fetchone()
        net = rows["expense"] + rows["income"]
        return {"expense":rows["expense"],"income":rows["income"],"net":net}

@app.post("/records",status_code=201)
def add_record(record:RecordIn):
    with connect() as conn:
        cur = conn.execute("INSERT INTO records(amount,note,category_id) VALUES (?,?,?)",(record.amount,record.note,record.category_id))
        new_id = cur.lastrowid
    return {"ok":True,"id":new_id}

@app.post("/records/bulk",status_code=201)
def bulk_record(bulk:RecordBulkIn):
    with connect() as conn:
        if not bulk.items:
            raise HTTPException(status_code=400,detail="传入数据为空")
        inserted = 0
        for item in bulk.items:
            cur = conn.execute("INSERT INTO records (amount,note,category_id) VALUES (?,?,?)",(item.amount,item.note,item.category_id))
            inserted += cur.rowcount
        cur = conn.execute("SELECT COUNT(*) FROM records")
        total = cur.fetchone()[0]
    return {"ok":True,"inserted":inserted,"total":total}

@app.put("/records/{record_id}")
def put_record(record_id:int,record:RecordIn):
    with connect() as conn:
        cur = conn.execute("UPDATE records SET amount=?,note=?,category_id=? WHERE id=?", (record.amount, record.note, record.category_id, record_id))
        if cur.rowcount == 0:
            raise HTTPException(status_code=404,detail="未找到数据")
        cur = conn.execute("SELECT * FROM records WHERE id=?",(record_id,))
    return dict(cur.fetchone())

@app.patch("/records/{record_id}")
def patch_record(record_id:int,patch:RecordPatch):
    allow_keys = ["amount","note"]
    changes = patch.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=400, detail="没有需要修改的数据")
    keys,values = [],[]
    for key,value in changes.items():
        if key not in allow_keys:
            raise HTTPException(status_code=400, detail="不认识的数据")
        else:
            keys.append(f"{key}=?")
            values.append(value)
    texts = ",".join(keys)
    values.append(record_id)
    with connect() as conn:
        cur = conn.execute(f"UPDATE records SET {texts} WHERE id=?",tuple(values))
        if cur.rowcount == 0:
            raise HTTPException(status_code=404,detail="未找到数据")
        cur = conn.execute("SELECT * FROM records WHERE id=?", (record_id,))
    return dict(cur.fetchone())

@app.delete("/records/{record_id}",status_code=204)
def delete_record(record_id:int):
    with connect() as conn:
        cur = conn.execute("DELETE FROM records WHERE id=?",(record_id,))
        if cur.rowcount == 0:
            raise HTTPException(status_code=404,detail="找不到文件")
    return None

#验证索引
with connect() as conn:
    cur = conn.execute("EXPLAIN QUERY PLAN SELECT * FROM records WHERE category_id = 1;")
    result = cur.fetchall()
    for row in result:
        print(row['detail'])


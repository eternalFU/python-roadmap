from fastapi import FastAPI, HTTPException, Query
from models import RecordIn ,RecordPatch, RecordBulkIn
from db import connect, init_db

init_db()
app = FastAPI()

@app.get("/records")
def list_record(
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    q: str | None = None,
    category_id: int | None = None,
):
    where, params = [], []
    if q:
        where.append("note LIKE %s")
        params.append(f"%{q}%")
    if category_id is not None:
        where.append("category_id = %s")
        params.append(category_id)
    where_sql = ("WHERE " + " AND ".join(where)) if where else ""

    with connect() as conn:
        with conn.cursor() as cur:
            cur.execute(f"SELECT COUNT(*) AS n FROM records {where_sql}", params)
            total = cur.fetchone()["n"]
            cur.execute(
                f"SELECT * FROM records {where_sql} ORDER BY id LIMIT %s OFFSET %s",
                params + [limit, offset],
            )
            rows = cur.fetchall()
    return {"total": total, "items": rows}

@app.get("/records/{record_id}")
def get_record(record_id:int):
    with connect() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM records WHERE id = %s",(record_id,))
            row = cur.fetchone()
    if row is None:
        raise HTTPException(status_code=404,detail="查不到对应数据")
    return row

@app.get("/stats/by-category")
def stats_by_category():
    with connect() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT 
                    COALESCE(c.name,'未分类') AS category,
                    COUNT(*) AS n,
                    COALESCE(SUM(r.amount),0) AS total
                FROM records AS r 
                LEFT JOIN categories c ON r.category_id = c.id
                WHERE r.amount < 0 
                GROUP BY c.id,c.name 
                ORDER BY total
            """)
            rows = cur.fetchall()
    return {"items": rows}

@app.get("/stats/summary")
def get_summary():
    with connect() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT 
                    COALESCE(SUM(CASE WHEN amount > 0 THEN amount ELSE 0 END),0) AS income,
                    COALESCE(SUM(CASE WHEN amount < 0 THEN amount ELSE 0 END),0) AS expense
                FROM records
            """)
            row = cur.fetchone()
    expense = float(row["expense"])
    income = float(row["income"])
    return {"expense":expense,"income":income,"net":expense + income}

@app.post("/records",status_code=201)
def add_record(record:RecordIn):
    with connect() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO records(amount,note,category_id) VALUES (%s,%s,%s)",
                (record.amount,record.note,record.category_id),
            )
            new_id = cur.lastrowid
        conn.commit()
    return {"ok":True,"id":new_id}

@app.post("/records/bulk",status_code=201)
def bulk_record(bulk:RecordBulkIn):
    if not bulk.items:
        raise HTTPException(status_code=400,detail="传入数据为空")

    rows = [(r.amount,r.note,r.category_id) for r in bulk.items]
    with connect() as conn:
        with conn.cursor() as cur:
            cur.executemany(
                "INSERT INTO records (amount,note,category_id) VALUES (%s,%s,%s)",
                rows,
            )
            inserted = cur.rowcount
            cur.execute("SELECT COUNT(*) AS n FROM records")
            total = cur.fetchone()["n"]
        conn.commit()
    return {"ok":True,"inserted":inserted,"total":total}

@app.put("/records/{record_id}")
def put_record(record_id:int,record:RecordIn):
    with connect() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE records SET amount=%s,note=%s,category_id=%s WHERE id=%s",
                (record.amount, record.note, record.category_id, record_id)
            )
            if cur.rowcount == 0:
                raise HTTPException(status_code=404,detail="未找到数据")
            cur.execute("SELECT * FROM records WHERE id=%s",(record_id,))
            row = cur.fetchone()
        conn.commit()
    return row

@app.patch("/records/{record_id}")
def patch_record(record_id:int,patch:RecordPatch):
    allow_keys = ["amount","note","category_id"]
    changes = patch.model_dump(exclude_unset=True)
    if not changes:
        raise HTTPException(status_code=400, detail="没有需要修改的数据")

    keys,values = [],[]
    for key,value in changes.items():
        if key not in allow_keys:
            raise HTTPException(status_code=400, detail="不认识的数据")
        else:
            keys.append(f"{key}=%s")
            values.append(value)

    sql = f"UPDATE records SET {','.join(keys)} WHERE id = %s"
    with connect() as conn:
        with conn.cursor() as cur:
            cur.execute(sql,tuple(values)+(record_id,))
            if cur.rowcount == 0:
                raise HTTPException(status_code=404,detail="未找到数据")
            cur.execute("SELECT * FROM records WHERE id = %s", (record_id,))
            row = cur.fetchone()
        conn.commit()
    return row

@app.delete("/records/{record_id}",status_code=204)
def delete_record(record_id:int):
    with connect() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM records WHERE id=%s",(record_id,))
            if cur.rowcount == 0:
                raise HTTPException(status_code=404,detail="找不到文件")
        conn.commit()
    return None
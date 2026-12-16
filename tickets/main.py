from fastapi import FastAPI, HTTPException, Query

from db import connect, init_db
from models import StatusIn, TicketIn

init_db()
app = FastAPI()

#状态：0 待处理 / 1 处理中 / 2 已完成
ALLOWED = {
    0:{1},
    1:{0,2},
    2:set(),
}

def can_transit(old:int,new:int)->bool:
    return new in ALLOWED.get(old,set())

@app.get("/tickets")
def list_tickets(
        status: int | None = None,
        limit: int = Query(10, ge=1, le=100),
        offset: int = Query(0, ge=0)
):
    where,params = [],[]
    if status is not None:
        where.append("status = %s")
        params.append(status)
    where_sql = ("WHERE " + " AND ".join(where)) if where else ""

    with connect() as conn:
        with conn.cursor() as cur:
            cur.execute(f"SELECT COUNT(*) AS n FROM tickets {where_sql}",params)
            total = cur.fetchone()["n"]
            cur.execute(
                f"SELECT * FROM tickets {where_sql} ORDER BY id DESC LIMIT %s OFFSET %s",
                params + [limit,offset],
            )
            rows = cur.fetchall()
    return {"total": total,"items": rows}

@app.get("/tickets/{ticket_id}")
def get_ticket(ticket_id: int):
    with connect() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM tickets WHERE id = %s",ticket_id)
            row = cur.fetchone()
        if row is None:
            raise HTTPException(status_code=404, detail="工单不存在")
        return row

@app.get("/tickets/{ticket_id}/logs")
def list_logs(ticket_id: int):
    with connect() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT * FROM ticket_logs WHERE ticket_id = %s ORDER BY id",
                (ticket_id,),
            )
            rows = cur.fetchall()
    return {"total": len(rows), "items": rows}

@app.post("/tickets",status_code=201)
def create_ticket(t: TicketIn):
    with connect() as conn:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO tickets(title, content, priority) VALUES (%s,%s,%s)",
                        (t.title,t.content,t.priority),
            )
            new_id = cur.lastrowid
        conn.commit()
    return get_ticket(new_id)

@app.patch("/tickets/{ticket_id}/status")
def change_status(ticket_id: int, body: StatusIn):
    conn = connect()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT status FROM tickets WHERE id = %s", (ticket_id,))
            row = cur.fetchone()
            if row is None:
                raise HTTPException(status_code=404, detail="工单不存在")

            old, new = row["status"], body.status
            if old == new:
                raise HTTPException(status_code=409, detail=f"状态已经是 {new}，无需修改")
            if not can_transit(old, new):
                raise HTTPException(status_code=409, detail=f"不允许状态从 {old} 变成 {new}")

            cur.execute("UPDATE tickets SET status = %s WHERE id = %s", (new, ticket_id))
            cur.execute(
                "INSERT INTO ticket_logs (ticket_id, old_status, new_status) VALUES (%s, %s, %s)",
                (ticket_id, old, new),
            )
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    return get_ticket(ticket_id)
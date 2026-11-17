import sqlite3
from db import connect

src = sqlite3.connect(r"D:\python_project\python-roadmap\d07_sql\ledger.db")
src.row_factory = sqlite3.Row

cats = src.execute("SELECT * FROM categories").fetchall()
recs = src.execute("SELECT * FROM records").fetchall()
print("读到", len(cats), "个分类，", len(recs), "条记录")

with connect() as conn:
    with conn.cursor() as cur:
        cur.executemany(
            "INSERT INTO categories (id, name) VALUES (%s, %s)",
            [(c["id"], c["name"]) for c in cats],
        )
        cur.executemany(
            "INSERT INTO records (id, amount, note, category_id) VALUES (%s, %s, %s, %s)",
            [(r["id"], r["amount"], r["note"], r["category_id"]) for r in recs],
        )
    conn.commit()
print("完成")
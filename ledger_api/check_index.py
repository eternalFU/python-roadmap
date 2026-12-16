from db import connect

SQL = "EXPLAIN SELECT * FROM records WHERE category_id = 1"

with connect() as conn:
    with conn.cursor() as cur:
        cur.execute(SQL)
        for row in cur.fetchall():
            print(row)
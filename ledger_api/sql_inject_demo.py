from db import connect

evil = "' OR '1'='1"

with connect() as conn:
    with conn.cursor() as cur:
        # ① 拼接（危险）
        sql_bad = f"SELECT COUNT(*) AS n FROM records WHERE note = '{evil}'"
        print("拼接版 SQL：", sql_bad)
        cur.execute(sql_bad)
        print("拼接版结果：", cur.fetchone())

        # ② 参数化（安全）
        cur.execute("SELECT COUNT(*) AS n FROM records WHERE note = %s", (evil,))
        print("参数化结果：", cur.fetchone())
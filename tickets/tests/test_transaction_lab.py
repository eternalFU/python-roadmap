import pymysql.err

from db import connect

def test_rollback_undoes_earlier_statements():
    """实验：一组写操作里第二条失败，第一条必须被撤销（连 INSERT 的工单都不该留下）。

    这不是业务用例，是给事务本身做的对照实验
    """
    conn = connect()
    try:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO tickets (title,content) VALUES ('lab', 'rollback')")
            tid = cur.lastrowid
            cur.execute("UPDATE tickets SET status = 1 WHERE id = %s",(tid,))

            try:
                cur.execute("INSERT INTO no_such_table (x) VALUES (1)")
            except pymysql.err.ProgrammingError:
                pass

        conn.rollback()

        with conn.cursor() as cur:
            cur.execute("SELECT status FROM tickets WHERE id = %s",(tid,))
            assert cur.fetchone() is None
    finally:
        conn.close()
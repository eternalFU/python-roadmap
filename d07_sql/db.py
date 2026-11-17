import os
import sqlite3

DATA_FILE = os.path.join(os.path.dirname(__file__),"ledger.db")

def connect():
    conn = sqlite3.connect(DATA_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS records(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                amount REAL NOT NULL,
                note TEXT NOT NULL DEFAULT ''
            );
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS categories (
                id   INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE
            );
        """)
        cur = conn.execute("PRAGMA table_info(records)")
        columns = [row["name"] for row in cur.fetchall()]

        if "category_id" not in columns:
            conn.execute("ALTER TABLE records ADD COLUMN category_id INTEGER;")

        conn.execute("""
                    CREATE INDEX IF NOT EXISTS idx_records_category_id ON records (category_id);
                """)
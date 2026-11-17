import os

import pymysql
from dotenv import load_dotenv

load_dotenv()

DB_CONF = dict(
    host=os.getenv("DB_HOST", "127.0.0.1"),
    port=int(os.getenv("DB_PORT", "3306")),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME"),
    charset="utf8mb4",
    cursorclass=pymysql.cursors.DictCursor,
)


def connect():
    return pymysql.connect(**DB_CONF)


def init_db():
    with connect() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS categories (
                    id   INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(50) NOT NULL UNIQUE
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS records (
                    id          INT AUTO_INCREMENT PRIMARY KEY,
                    amount      DECIMAL(10,2) NOT NULL,
                    note        VARCHAR(255) NOT NULL DEFAULT '',
                    category_id INT NULL,
                    KEY idx_records_category_id (category_id)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """)
        conn.commit()
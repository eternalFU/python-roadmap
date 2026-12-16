import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

os.environ["DB_NAME"] = "tickets_test"

from fastapi.testclient import TestClient  # noqa: E402

from db import connect                # noqa: E402
from main import app                  # noqa: E402


@pytest.fixture()
def client():
    """每个用例拿到一个干净的客户端"""
    return TestClient(app)

@pytest.fixture()
def raw_client():
    return TestClient(app, raise_server_exceptions=False)

@pytest.fixture(autouse=True)
def clean_records():
    """每个用例开始前清空记录表（autouse = 自动生效，不用手写参数）"""
    with connect() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM ticket_logs")
            cur.execute("DELETE FROM tickets")
        conn.commit()
    yield

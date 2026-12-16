from unittest.mock import patch

import pymysql

def test_db_down_returns_500(raw_client):
    with patch("main.connect",side_effect=pymysql.err.OperationalError(2003,"Can't connect")):
        resp = raw_client.get("/records")

    assert resp.status_code == 500

#失败案例
# def test_db_down_returns_500_2(raw_client):
#     with patch("db.connect",side_effect=pymysql.err.OperationalError(2003,"Can't connect")):
#         resp = raw_client.get("/records")
#
#     assert resp.status_code == 500

def test_bulk_empty_does_not_touch_db(client):
    with patch("main.connect") as mock_connect:
        resp = client.post("/records/bulk",json={"items":[]})

    assert resp.status_code == 400
    mock_connect.assert_not_called()
import pytest

from db import connect


def seed(client):
    """建 2 条工单，返回 id 列表 [id1, id2]。

       注意返回值是列表：需要单个 id 的地方写 seed(client)[0]。
       """
    rows = [
        {"title": "string","content": "string","priority": 1},
        {"title": "string","content": "string","priority": 1}
    ]
    ids = []
    for r in rows:
        resp = client.post("/tickets",json=r)
        assert resp.status_code == 201
        ids.append(resp.json()["id"])
    return ids

def test_create_ticket_returns_201(client):
    """创建成功后状态码为201，且id和创建时间应自动创建，status创建默认值0"""
    resp = client.post("/tickets",json={"title": "string","content": "string","priority": 1})
    assert resp.status_code == 201
    assert "id" in resp.json()
    assert "created_at" in resp.json()
    assert resp.json()["status"] == 0

def test_create_ticket_missing_title_422(client):
    """创建时如果title为空，状态码应返回422"""
    resp = client.post("/tickets",json={"title": "","content": "string","priority": 1})
    assert resp.status_code == 422

def test_create_ticket_title_too_long_422(client):
    """创建时如果title长度超出预设值，状态码应返回422"""
    resp = client.post("/tickets",json={"title": "a" * 101,"content": "string","priority": 1})
    assert resp.status_code == 422

def test_list_default_pagination(client):
    """查找全部信息时，使用默认值正常运行，limit默认值10成功使用，状态码应返回200"""
    for i in range(6):
        seed(client)
    resp = client.get("/tickets")
    assert resp.status_code == 200
    assert resp.json()["total"] == 12
    assert len(resp.json()["items"]) == 10

def test_list_filter_by_status(client):
    """当通过status查找数据时，数量正确，状态码应返回200"""
    tids = seed(client)
    for tid in tids:
        resp = client.patch(f"/tickets/{tid}/status",json={"status":1})
        assert resp.status_code == 200
    resp2 = client.get("/tickets",params={"status":1})
    assert resp2.status_code == 200
    assert resp2.json()["total"] == 2

def test_get_ticket_not_found_404(client):
    """查找不存在的id时，状态码应返回404"""
    resp = client.get("/tickets/99999")
    assert resp.status_code == 404

def test_change_status_valid_0_to_1(client):
    """修改状态时，状态码应返回200"""
    tid = seed(client)[0]
    assert client.get(f"/tickets/{tid}").json()["status"] == 0
    resp = client.patch(f"/tickets/{tid}/status",json={"status":1})
    assert resp.status_code == 200
    assert resp.json()["status"] == 1

def test_change_status_to_same_409(client):
    """同一状态重复提交返回 409，不是 200——本项目选择"冲突"语义而非幂等。"""
    tid = seed(client)[0]
    resp = client.patch(f"/tickets/{tid}/status",json={"status":0})
    assert resp.status_code == 409
    assert "状态已经是" in resp.json()["detail"]

@pytest.mark.parametrize("body",[
    {"old_status":0,"new_status":2},
    {"old_status":2,"new_status":1},
    {"old_status":2,"new_status":0},
])
def test_invalid_transition_409(client,body):
    """已完成是终态：0→2 跳级、2→1 / 2→0 回退都必须 409。

       先沿合法路径 0→1→2 把工单推到 body["old_status"]，再尝试非法迁移——
       否则 409 会因为"起点不对"而假绿。
       """
    tid = seed(client)[0]
    resp1 = client.get(f"/tickets/{tid}")
    now_status = resp1.json()["status"]
    if now_status != body["old_status"]:
        assert client.patch(f"/tickets/{tid}/status",json={"status":1}).status_code == 200
        if body["old_status"] == 2:
            assert client.patch(f"/tickets/{tid}/status",json={"status":2}).status_code == 200
    resp2 = client.patch(f"/tickets/{tid}/status",json={"status":body["new_status"]})
    assert resp2.status_code == 409
    assert "不允许" in resp2.json()["detail"]

def test_change_status_not_found_404(client):
    """修改数据时无法修改id不存在的数据，状态码应返回404"""
    resp = client.patch("/tickets/99999/status",json={"status":1})
    assert resp.status_code == 404

def test_change_status_bad_value_422(client):
    """无效状态，状态码应返回422"""
    tid = seed(client)[0]
    resp = client.patch(f"/tickets/{tid}/status", json={"status": 99})
    assert resp.status_code == 422

def test_updated_at_changes_after_transition(client):
    """改状态后 updated_at 必须被刷新。

        DATETIME 只有秒级精度，POST 和 PATCH 常在同一秒内，直接比较会红，
        所以先把时间拨到 2000-01-01，让"是否刷新"成为唯一变量。
        """
    tid = seed(client)[0]
    with connect() as conn:
        with conn.cursor() as cur:
            cur.execute("UPDATE tickets SET updated_at = '2000-01-01 00:00:00' WHERE id = %s",tid)
        conn.commit()
    resp1 = client.get(f"/tickets/{tid}")
    assert resp1.status_code == 200
    old_time = resp1.json()["updated_at"]
    assert client.patch(f"/tickets/{tid}/status", json={"status": 1}).status_code == 200
    resp2 = client.get(f"/tickets/{tid}")
    assert resp2.status_code == 200
    new_time = resp2.json()["updated_at"]
    assert old_time.startswith("2000-01-01")
    assert old_time != new_time

def test_create_ticket_bad_priority_422(client):
    """priority 必须是 1/2/3：Literal 守住了它，写 int 就会让 99 一路存进库。"""
    resp = client.post("/tickets", json={"title": "t", "content": "c", "priority": 99})
    assert resp.status_code == 422


def test_change_status_writes_log(client):
    """合法迁移必须留一条审计记录：0->1 之后 logs 里恰好有一条（0,1)。

    这条守的是"状态变更与日志绑定"——只改状态不写日志，审计链就断了
    """
    tid = seed(client)[0]
    assert client.patch(f"/tickets/{tid}/status",json={"status":1}).status_code == 200

    logs = client.get(f"/tickets/{tid}/logs").json()
    assert logs["total"] == 1
    assert logs["items"][0]["old_status"] == 0
    assert logs["items"][0]["new_status"] == 1

def test_logs_are_ordered(client):
    """合法迁移必须把每个步骤的审计记录都保留：0->2需要经过 0->1,1->2
    之后 logs 里要有两条，包括（0,1),（1,2）。

    这条证明多轮步骤必须把每个步骤都保存下来
    """
    tid = seed(client)[0]
    assert client.patch(f"/tickets/{tid}/status",json={"status":1}).status_code == 200
    assert client.patch(f"/tickets/{tid}/status", json={"status": 2}).status_code == 200

    logs = client.get(f"/tickets/{tid}/logs").json()
    assert logs["total"] == 2
    assert logs["items"][0]["old_status"] == 0
    assert logs["items"][0]["new_status"] == 1
    assert logs["items"][1]["old_status"] == 1
    assert logs["items"][1]["new_status"] == 2

def test_rejected_transition_writes_no_log(client):
    """非法迁移被 409 拒绝时，不能留下任何日志。

    这条证明校验发生在写库之前：如果先 UPDATE 再校验，日志就会多出一条脏数据。
    """
    tid = seed(client)[0]
    assert client.patch(f"/tickets/{tid}/status",json={"status":2}).status_code == 409

    logs = client.get(f"/tickets/{tid}/logs").json()
    assert logs["total"] == 0
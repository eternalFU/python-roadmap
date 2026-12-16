import pytest

def seed(client):
    rows = [
        {"amount": -35.5, "note": "午饭", "category_id": 1},
        {"amount": -16.5, "note": "晚饭", "category_id": 1},
        {"amount": 100, "note": "工资", "category_id": None}
    ]
    ids = []
    for r in rows:
        resp = client.post("/records",json=r)
        assert resp.status_code == 201
        ids.append(resp.json()["id"])
    return ids

def test_filter_keyword_and_category_combined(client):
    seed(client)
    body = client.get("/records",params={"q":"饭","category_id":1}).json()
    assert body["total"] == 2
    assert {i["note"] for i in body["items"]} == {"午饭","晚饭"}

    body2 = client.get("/records",params={"q":"饭","category_id":2}).json()
    assert body2["total"] == 0

def test_filter_empty_keyword_ignored(client):
    seed(client)
    body = client.get("/records",params={"q":""}).json()
    assert body["total"] == 3

def test_patch_multiple_fields_at_once(client):
    pid = seed(client)[0]
    before = client.get(f"/records/{pid}").json()

    resp = client.patch(f"/records/{pid}",json={"amount":12,"note":"改了"})
    assert resp.status_code == 200

    after = client.get(f"/records/{pid}").json()
    assert float(after["amount"]) == 12
    assert after["note"] == "改了"
    assert after["category_id"] == before["category_id"]

def test_patch_category_id(client):
    pid = seed(client)[0]
    resp = client.patch(f"/records/{pid}",json={"category_id":2})
    assert resp.status_code == 200
    assert client.get(f"/records/{pid}").json()["category_id"] == 2

def test_patch_category_id_to_null(client):
    pid = seed(client)[0]
    assert client.get(f"/records/{pid}").json()["category_id"] == 1

    resp = client.patch(f"/records/{pid}",json={"category_id":None})
    assert resp.status_code == 200
    assert client.get(f"/records/{pid}").json()["category_id"] is None

def test_stats_summary_on_empty_db(client):
    resp = client.get("/stats/summary")
    assert resp.status_code == 200
    assert resp.json() == {"expense":0.0,"income":0.0,"net":0.0}

def test_stats_by_category_on_empty_db(client):
    resp = client.get("/stats/by-category")
    assert resp.status_code == 200
    assert resp.json()["items"] == []

def test_get_after_delete_returns_404(client):
    rid = seed(client)[0]
    assert client.delete(f"/records/{rid}").status_code == 204
    assert client.get(f"/records/{rid}").status_code == 404

def test_amount_two_decimals_preserved(client):
    resp = client.post("/records",json={"amount":-35.55})
    assert resp.status_code == 201
    got = client.get(f"/records/{resp.json()['id']}").json()
    assert got["amount"] == -35.55

@pytest.mark.parametrize("bad_body",[
    {"amount":"abc"},
    {"amount":None},
    {}
])
def test_422_detail_has_location(client,bad_body):
    resp = client.post("/records",json=bad_body)
    assert resp.status_code == 422

    detail = resp.json()["detail"]
    assert isinstance(detail, list) and detail
    first = detail[0]
    assert {"loc", "msg", "type"} <= set(first.keys())
    assert first["loc"][-1] == "amount"

def test_put_same_value_should_not_404(client):
    """已知缺陷 BUG-01：PUT 提交与库中原值完全相同的 body，会被误判为"记录不存在"。

    断言的是【当前错误行为】。若本用例变红，说明 BUG-01 已修复，
    请把断言改成 200，并从 缺陷记录.md 撤掉该条。
    """
    pid = seed(client)[0]
    old = client.get(f"/records/{pid}").json()

    resp = client.put(f"/records/{pid}",json={
        "amount": float(old["amount"]),
        "note": old["note"],
        "category_id": old["category_id"],
    })
    assert resp.status_code == 404
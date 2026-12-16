import pytest


def seed(client):
    rows = [
        {"amount": -35.5, "note": "午饭", "category_id": 1},
        {"amount": -16.5, "note": "晚饭", "category_id": 1},
        {"amount": 100,   "note": "工资", "category_id": None},
    ]
    ids = []
    for r in rows:
        resp = client.post("/records", json=r)
        assert resp.status_code == 201
        ids.append(resp.json()["id"])
    return ids

def test_list_exact_page(client):
    seed(client)
    body = client.get("/records", params={"limit": 2}).json()
    assert body["total"] == 3
    assert len(body["items"]) == 2
    assert [i["note"] for i in body["items"]] == ["午饭", "晚饭"]   # 连顺序一起断言

def test_second_page_total_unchanged(client):
    seed(client)
    body = client.get("/records", params={"limit": 2, "offset": 2}).json()
    assert body["total"] == 3          # ← 你 D7 那个 bug 就死在这一行
    assert len(body["items"]) == 1


def test_filter_by_keyword(client):
    seed(client)
    body = client.get("/records", params={"q": "饭"}).json()
    assert body["total"] == 2
    assert {i["note"] for i in body["items"]} == {"午饭", "晚饭"}


def test_filter_by_category(client):
    seed(client)
    body = client.get("/records", params={"category_id": 1}).json()
    assert body["total"] == 2

def test_list_records_returns_page_shape(client):
    """列表接口：200 + total/items 两个键"""
    seed(client)
    resp = client.get("/records", params={"limit": 2})
    assert resp.status_code == 200

    body = resp.json()
    assert set(body.keys()) == {"total", "items"}
    assert isinstance(body["total"], int)
    assert isinstance(body["items"], list)
    assert len(body["items"]) == 2

def test_create_then_get(client):
    resp = client.post("/records",json={"amount":-12.5,"note":"__pytest__新建"})
    assert resp.status_code == 201

    new_id = resp.json()["id"]
    try:
        got = client.get(f"/records/{new_id}")
        assert got.status_code == 200
        assert got.json()["note"] == "__pytest__新建"
        assert float(got.json()["amount"]) == -12.5
    finally:
        client.delete(f"/records/{new_id}")

@pytest.mark.parametrize("bad_limit",[0,-1,101,1000])
def test_list_limit_out_of_range(client,bad_limit):
    resp = client.get("/records",params={"limit":bad_limit})
    assert resp.status_code == 422,f"limit={bad_limit} 应该 422，实际{resp.status_code}"

def test_delete_twice_then_404(client):
    resp = client.post("/records",json={"amount":-10,"note":"__pytest__"})
    assert resp.status_code == 201
    new_id = resp.json()["id"]
    delete1 = client.delete(f"/records/{new_id}")
    assert delete1.status_code == 204
    assert delete1.text == ""
    delete2 = client.delete(f"/records/{new_id}")
    assert delete2.status_code == 404
    assert "detail" in delete2.json()

@pytest.mark.parametrize("bad_body",[
    {"amount":"abc"},
    {"amount":None},
    {},
])
def test_create_invalid_amount(client,bad_body):
    resp = client.post("/records",json=bad_body)
    assert resp.status_code == 422

def test_get_record_not_found(client):
    bad_id = 999999999
    resp = client.get(f"/records/{bad_id}")
    assert resp.status_code == 404

    details = resp.json()["detail"]
    assert details == "未找到数据"

def test_patch_single_field_keeps_others_unchanged(client):
    patch_id = seed(client)[0]
    new_amount = 999
    resp1 = client.get(f"/records/{patch_id}")
    assert resp1.status_code == 200
    old_note = resp1.json()["note"]
    resp2 = client.patch(f"/records/{patch_id}",json={"amount":new_amount})
    assert resp2.status_code == 200
    resp3 = client.get(f"/records/{patch_id}")
    assert resp3.status_code == 200
    new_note = resp3.json()["note"]
    assert new_note == old_note
    assert float(resp3.json()["amount"]) == 999

def test_patch_nonexistent_record_returns_404(client):
    bad_id = 999999999
    new_amount = 999
    resp = client.patch(f"/records/{bad_id}",json={"amount":new_amount})
    assert resp.status_code == 404

def test_patch_empty_body_returns_400(client):
    patch_id = seed(client)[0]
    resp = client.patch(f"/records/{patch_id}",json={})
    assert resp.status_code == 400

def test_put_replaces_all_fields(client):
    put_id = seed(client)[0]
    new_amount = 999
    resp = client.put(f"/records/{put_id}",json={"amount":new_amount})
    assert resp.status_code == 200
    new_note = resp.json()["note"]
    new_category_id = resp.json()["category_id"]
    assert new_note == ""
    assert new_category_id is None

def test_put_nonexistent_returns_404(client):
    resp = client.put("/records/999999999", json={"amount": 1})
    assert resp.status_code == 404

def test_bulk_create_records_success(client):
    data = [{
                "amount": 11, "note": "a", "category_id": 1
            },
            {
                "amount": 22, "note": "b", "category_id": 2
            },
            {
                "amount": 44, "note": "c", "category_id": 3
            }]
    resp = client.post("/records/bulk",json={"items":data})
    assert resp.status_code == 201
    inserted = resp.json()["inserted"]
    total = resp.json()["total"]
    assert inserted == 3
    assert total == 3

def test_bulk_create_empty_list_returns_400(client):
    resp = client.post("/records/bulk",json={"items":[]})
    assert resp.status_code == 400

def test_bulk_create_rollback_on_failure(raw_client,client):
    data = [{
            "amount": 11, "note": "a", "category_id": 1
        },
        {
            "amount": 22, "note": "x"*300, "category_id": 2
        },
        {
            "amount": 44, "note": "c", "category_id": 3
        }]
    resp1 = client.get("/records")
    assert resp1.status_code == 200
    old_total = resp1.json()["total"]
    resp2 = raw_client.post("/records/bulk",json={"items":data})
    assert resp2.status_code == 500
    resp3 = client.get("/records")
    assert resp3.status_code == 200
    new_total = resp3.json()["total"]
    assert new_total == old_total

def test_stats_by_category_includes_uncategorized(client):
    resp1 = client.post("/records",json={"amount":-10,"note":"aaa","category_id":999})
    assert resp1.status_code == 201
    resp2 = client.get("/stats/by-category")
    assert resp2.status_code == 200
    assert resp2.json()["items"][0]["category"] == "未分类"
    assert resp2.json()["items"][0]["total"] == -10

def test_stats_summary_net_amount_calculation(client):
    seed(client)
    resp = client.get("/stats/summary")
    assert resp.status_code == 200
    result = resp.json()
    assert result["expense"] == -52.0
    assert result["income"] == 100.0
    assert result["net"] == 48.0

def test_search_sql_injection_prevention(client):
    resp = client.get("/records",params={"q":"' OR '1'='1"})
    assert resp.status_code == 200
    assert resp.json()["total"] == 0

def test_pagination_offset_out_of_bounds_returns_empty(client):
    resp = client.get("/records",params={"offset":999999999})
    assert resp.status_code == 200
    assert resp.json()["items"] == []

def seed_many(client, n=12):
    for i in range(n):
        assert client.post("/records", json={"amount": -1, "note": f"n{i}"}).status_code == 201

def test_list_default_limit(client):
    seed_many(client, 12)
    body = client.get("/records").json()
    assert body["total"] == 12
    assert len(body["items"]) == 10

def test_list_limit_min(client):
    seed_many(client, 3)
    body = client.get("/records", params={"limit": 1}).json()
    assert len(body["items"]) == 1

def test_list_limit_max(client):
    seed_many(client, 3)
    body = client.get("/records", params={"limit": 100}).json()
    assert body["total"] == 3
    assert len(body["items"]) == 3

def test_list_limit_type_error(client):
    resp = client.get("/records", params={"limit": "abc"})
    assert resp.status_code == 422
    assert resp.json()["detail"][0]["loc"] == ["query", "limit"]

def test_amount_upper_bound_ok(client):
    resp = client.post("/records", json={"amount": 99999999.99})
    assert resp.status_code == 201
    got = client.get(f"/records/{resp.json()['id']}").json()
    assert float(got["amount"]) == 99999999.99

def test_amount_overflow_returns_500(raw_client):
    resp = raw_client.post("/records", json={"amount": 100000000})
    assert resp.status_code == 500

def test_note_max_length_ok(client):
    assert client.post("/records", json={"amount": -1, "note": "x" * 255}).status_code == 201

def test_note_too_long_returns_500(raw_client):
    assert raw_client.post("/records", json={"amount": -1, "note": "x" * 256}).status_code == 500

@pytest.mark.parametrize("body", [
    {"amount": -35.5, "note": "午饭"},   # [0] 支出
    {"amount": 0,     "note": "零"},     # [1] 零值
    {"amount": 100,   "note": "工资"},   # [2] 收入
    {"amount": -1},                      # [3] note 缺省 → ""
])
def test_create_valid_amounts(client, body):
    resp = client.post("/records", json=body)
    assert resp.status_code == 201

    got = client.get(f"/records/{resp.json()['id']}").json()
    assert float(got["amount"]) == float(body["amount"])
    if "note" in body:
        assert got["note"] == body["note"]
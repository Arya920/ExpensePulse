from fastapi.testclient import TestClient

from api.main import create_app


def make_client(tmp_path, monkeypatch):
    monkeypatch.setenv("AUTH_TOKEN", "test-token")
    return TestClient(create_app(str(tmp_path / "expenses.db")))


def test_create_and_list_expenses(tmp_path, monkeypatch):
    client = make_client(tmp_path, monkeypatch)
    res = client.post(
        "/api/v1/expenses",
        json={"description": "Team lunch", "amount": 42.5, "category": "food"},
        headers={"Authorization": "Bearer test-token"},
    )
    assert res.status_code == 201
    items = client.get("/api/v1/expenses").json()
    assert len(items) == 1
    assert items[0]["description"] == "Team lunch"


def test_filter_expenses_by_category(tmp_path, monkeypatch):
    client = make_client(tmp_path, monkeypatch)
    headers = {"Authorization": "Bearer test-token"}
    client.post(
        "/api/v1/expenses",
        json={"description": "Metro pass", "amount": 15.0, "category": "travel"},
        headers=headers,
    )
    client.post(
        "/api/v1/expenses",
        json={"description": "Coffee", "amount": 6.0, "category": "food"},
        headers=headers,
    )

    travel_items = client.get("/api/v1/expenses", params={"category": "travel"}).json()
    assert len(travel_items) == 1
    assert travel_items[0]["description"] == "Metro pass"


def test_update_expense_and_error_cases(tmp_path, monkeypatch):
    client = make_client(tmp_path, monkeypatch)
    headers = {"Authorization": "Bearer test-token"}
    created = client.post(
        "/api/v1/expenses",
        json={"description": "Cab ride", "amount": 18.0, "category": "travel"},
        headers=headers,
    ).json()

    updated = client.patch(
        f"/api/v1/expenses/{created['id']}",
        json={"amount": 22.5, "category": "general"},
        headers=headers,
    )
    assert updated.status_code == 200
    assert updated.json()["amount"] == 22.5
    assert updated.json()["category"] == "general"

    assert client.patch(
        f"/api/v1/expenses/{created['id']}", json={"amount": 10.0}
    ).status_code == 401

    missing = client.patch(
        "/api/v1/expenses/999", json={"amount": 10.0}, headers=headers
    )
    assert missing.status_code == 404
    assert missing.json()["error"]["code"] == "not_found"


def test_rejects_missing_token_and_non_positive_amount(tmp_path, monkeypatch):
    client = make_client(tmp_path, monkeypatch)
    unauth = client.post(
        "/api/v1/expenses",
        json={"description": "Coffee", "amount": 5.0},
    )
    assert unauth.status_code == 401

    bad_amt = client.post(
        "/api/v1/expenses",
        json={"description": "Coffee", "amount": -3.0},
        headers={"Authorization": "Bearer test-token"},
    )
    assert bad_amt.status_code == 400
    assert bad_amt.json()["error"]["code"] == "invalid_amount"
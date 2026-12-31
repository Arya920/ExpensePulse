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
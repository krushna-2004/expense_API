"""
Test suite for the Personal Expense Tracker API.

Each test function gets a fresh, isolated JSON data file (via the
`client` fixture below) so tests never interfere with each other or with
any real data.json used outside of testing.
"""
import importlib
import os
import sys

import pytest
from fastapi.testclient import TestClient

# Make sure `src` is importable when tests are run from the repo root.
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


@pytest.fixture()
def client(tmp_path, monkeypatch):
    """
    Provide a TestClient backed by a temporary, empty data file.

    We set EXPENSES_DATA_FILE before importing/reloading src.app so the
    Storage instance inside the app points at an isolated file per test.
    """
    data_file = tmp_path / "test_data.json"
    monkeypatch.setenv("EXPENSES_DATA_FILE", str(data_file))

    # Reload modules so the new env var takes effect (Storage is created
    # at import time in app.py).
    if "src.app" in sys.modules:
        importlib.reload(sys.modules["src.app"])
    else:
        import src.app  # noqa: F401

    from src import app as app_module

    with TestClient(app_module.app) as c:
        yield c


def make_expense(**overrides):
    payload = {
        "title": "Groceries",
        "amount": 42.50,
        "category": "Food",
        "date": "2026-01-15",
    }
    payload.update(overrides)
    return payload


# ---------------------------------------------------------------------
# Add expense
# ---------------------------------------------------------------------

def test_add_expense_returns_201_and_generated_id(client):
    resp = client.post("/expenses", json=make_expense())
    assert resp.status_code == 201
    body = resp.json()
    assert "id" in body and body["id"]
    assert body["title"] == "Groceries"
    assert body["amount"] == 42.50
    assert body["category"] == "Food"
    assert body["date"] == "2026-01-15"


def test_add_expense_rejects_negative_amount(client):
    resp = client.post("/expenses", json=make_expense(amount=-5))
    assert resp.status_code == 422


def test_add_expense_rejects_zero_amount(client):
    resp = client.post("/expenses", json=make_expense(amount=0))
    assert resp.status_code == 422


def test_add_expense_rejects_blank_title(client):
    resp = client.post("/expenses", json=make_expense(title="   "))
    assert resp.status_code == 422


def test_add_expense_rejects_missing_field(client):
    payload = make_expense()
    del payload["category"]
    resp = client.post("/expenses", json=payload)
    assert resp.status_code == 422


def test_add_expense_rejects_bad_date_format(client):
    resp = client.post("/expenses", json=make_expense(date="15-01-2026"))
    assert resp.status_code == 422


# ---------------------------------------------------------------------
# View all expenses
# ---------------------------------------------------------------------

def test_list_expenses_empty_initially(client):
    resp = client.get("/expenses")
    assert resp.status_code == 200
    assert resp.json() == []


def test_list_expenses_returns_all_added(client):
    client.post("/expenses", json=make_expense(title="Rent", amount=1000, category="Housing"))
    client.post("/expenses", json=make_expense(title="Coffee", amount=4.5, category="Food"))
    resp = client.get("/expenses")
    assert resp.status_code == 200
    titles = {e["title"] for e in resp.json()}
    assert titles == {"Rent", "Coffee"}


# ---------------------------------------------------------------------
# Filter by category
# ---------------------------------------------------------------------

def test_filter_by_category(client):
    client.post("/expenses", json=make_expense(title="Rent", amount=1000, category="Housing"))
    client.post("/expenses", json=make_expense(title="Coffee", amount=4.5, category="Food"))
    client.post("/expenses", json=make_expense(title="Snacks", amount=6.0, category="food"))

    resp = client.get("/expenses", params={"category": "Food"})
    assert resp.status_code == 200
    titles = {e["title"] for e in resp.json()}
    # category filter should be case-insensitive, matching both "Food" and "food"
    assert titles == {"Coffee", "Snacks"}


def test_filter_by_category_no_matches_returns_empty_list(client):
    client.post("/expenses", json=make_expense(category="Food"))
    resp = client.get("/expenses", params={"category": "Travel"})
    assert resp.status_code == 200
    assert resp.json() == []


# ---------------------------------------------------------------------
# Totals
# ---------------------------------------------------------------------

def test_total_overall(client):
    client.post("/expenses", json=make_expense(amount=10))
    client.post("/expenses", json=make_expense(amount=20.5))
    resp = client.get("/expenses/total")
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] == 30.5
    assert body["count"] == 2
    assert body["category"] is None


def test_total_by_category_query_param(client):
    client.post("/expenses", json=make_expense(amount=10, category="Food"))
    client.post("/expenses", json=make_expense(amount=5, category="Food"))
    client.post("/expenses", json=make_expense(amount=100, category="Rent"))

    resp = client.get("/expenses/total", params={"category": "Food"})
    body = resp.json()
    assert body["total"] == 15
    assert body["count"] == 2
    assert body["category"] == "Food"


def test_total_empty_is_zero(client):
    resp = client.get("/expenses/total")
    body = resp.json()
    assert body["total"] == 0
    assert body["count"] == 0


def test_total_by_category_breakdown_endpoint(client):
    client.post("/expenses", json=make_expense(amount=10, category="Food"))
    client.post("/expenses", json=make_expense(amount=5, category="Food"))
    client.post("/expenses", json=make_expense(amount=100, category="Rent"))

    resp = client.get("/expenses/total/by-category")
    assert resp.status_code == 200
    assert resp.json() == {"Food": 15, "Rent": 100}


# ---------------------------------------------------------------------
# Delete expense
# ---------------------------------------------------------------------

def test_delete_expense_removes_it(client):
    created = client.post("/expenses", json=make_expense()).json()
    expense_id = created["id"]

    resp = client.delete(f"/expenses/{expense_id}")
    assert resp.status_code == 200
    assert resp.json() == {"deleted": True, "id": expense_id}

    resp = client.get("/expenses")
    assert resp.json() == []


def test_delete_nonexistent_expense_returns_404(client):
    resp = client.delete("/expenses/does-not-exist")
    assert resp.status_code == 404


# ---------------------------------------------------------------------
# Persistence
# ---------------------------------------------------------------------

def test_data_persists_across_storage_reload(tmp_path):
    """Directly exercise the Storage class to confirm the JSON file round-trips."""
    from src.storage import Storage

    data_file = tmp_path / "persist_test.json"
    store1 = Storage(file_path=str(data_file))
    store1.add({"id": "abc123", "title": "Book", "amount": 15.0, "category": "Leisure", "date": "2026-02-01"})

    # A fresh Storage instance pointed at the same file should see the data.
    store2 = Storage(file_path=str(data_file))
    all_expenses = store2.get_all()
    assert len(all_expenses) == 1
    assert all_expenses[0]["title"] == "Book"

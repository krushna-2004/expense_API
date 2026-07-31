"""
Personal Expense Tracker API
=============================

Endpoints:
  POST   /expenses              Add a new expense
  GET    /expenses              List all expenses (optional ?category= filter)
  GET    /expenses/total        Total of all expenses (optional ?category= filter)
  DELETE /expenses/{expense_id} Delete an expense by id

Run with:  uvicorn src.app:app --reload
"""
import os
import uuid

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import JSONResponse

from .models import Expense, ExpenseCreate, TotalResponse
from .storage import Storage

# The JSON file used for persistence. Overridable via env var so tests
# (or a deployment) can point this somewhere else without touching code.
DATA_FILE = os.environ.get("EXPENSES_DATA_FILE", "data.json")

app = FastAPI(
    title="Personal Expense Tracker API",
    description="A small REST API to add, list, filter, total, and delete personal expenses.",
    version="1.0.0",
)

storage = Storage(file_path=DATA_FILE)


@app.get("/", tags=["health"])
def root():
    return {"status": "ok", "service": "expense-tracker-api"}


@app.post("/expenses", response_model=Expense, status_code=201, tags=["expenses"])
def add_expense(payload: ExpenseCreate):
    """Add a new expense. The server assigns a unique id."""
    expense = {
        "id": str(uuid.uuid4()),
        "title": payload.title,
        "amount": payload.amount,
        "category": payload.category,
        "date": payload.date.isoformat(),
    }
    storage.add(expense)
    return expense


@app.get("/expenses", response_model=list[Expense], tags=["expenses"])
def list_expenses(
    category: str | None = Query(
        default=None, description="Filter results to a single category (case-insensitive)"
    )
):
    """View all expenses, or filter by category via ?category=Food"""
    if category:
        return storage.get_by_category(category)
    return storage.get_all()


@app.get("/expenses/total", response_model=TotalResponse, tags=["expenses"])
def total_expenses(
    category: str | None = Query(
        default=None, description="Restrict the total to a single category"
    )
):
    """
    Calculate total expenses. With no query param, totals everything.
    With ?category=Food, totals only that category.
    """
    if category:
        matching = storage.get_by_category(category)
        total = round(sum(e["amount"] for e in matching), 2)
        return {"total": total, "category": category, "count": len(matching)}

    all_expenses = storage.get_all()
    total = round(sum(e["amount"] for e in all_expenses), 2)
    return {"total": total, "category": None, "count": len(all_expenses)}


@app.get("/expenses/total/by-category", tags=["expenses"])
def total_by_category():
    """Bonus helper: totals broken down per category in one call."""
    all_expenses = storage.get_all()
    totals: dict[str, float] = {}
    for e in all_expenses:
        totals[e["category"]] = round(totals.get(e["category"], 0) + e["amount"], 2)
    return totals


@app.delete("/expenses/{expense_id}", status_code=200, tags=["expenses"])
def delete_expense(expense_id: str):
    """Delete an expense by its id."""
    deleted = storage.delete(expense_id)
    if not deleted:
        raise HTTPException(status_code=404, detail=f"Expense with id '{expense_id}' not found")
    return {"deleted": True, "id": expense_id}


@app.exception_handler(404)
def not_found_handler(request, exc):
    return JSONResponse(status_code=404, content={"detail": str(exc.detail)})

"""Pydantic schemas used for request validation and response shaping."""
from datetime import date as date_type

from pydantic import BaseModel, Field, field_validator


class ExpenseCreate(BaseModel):
    title: str = Field(..., min_length=1, description="Short description of the expense")
    amount: float = Field(..., gt=0, description="Expense amount, must be positive")
    category: str = Field(..., min_length=1, description="e.g. Food, Travel, Rent")
    date: date_type = Field(..., description="Date the expense occurred, YYYY-MM-DD")

    @field_validator("title", "category")
    @classmethod
    def not_blank(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("must not be blank")
        return v


class Expense(BaseModel):
    id: str
    title: str
    amount: float
    category: str
    date: date_type


class TotalResponse(BaseModel):
    total: float
    category: str | None = None
    count: int

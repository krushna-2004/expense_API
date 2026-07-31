"""
Simple persistence layer for expenses.

Expenses are kept in memory (a dict keyed by id) for fast access, and
mirrored to a JSON file on disk so data survives server restarts.

The JSON file path can be overridden (e.g. by tests) via
`Storage(file_path=...)`, so each test run can point at its own temp file
instead of clobbering real data.
"""
import json
import os
import threading
from typing import Dict, List, Optional


class Storage:
    def __init__(self, file_path: str = "data.json"):
        self.file_path = file_path
        self._lock = threading.Lock()
        self._expenses: Dict[str, dict] = {}
        self._load()

    # -- persistence -------------------------------------------------
    def _load(self) -> None:
        if os.path.exists(self.file_path):
            try:
                with open(self.file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self._expenses = {item["id"]: item for item in data}
            except (json.JSONDecodeError, OSError):
                # Corrupt or unreadable file: start fresh rather than crash.
                self._expenses = {}
        else:
            self._expenses = {}

    def _save(self) -> None:
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(list(self._expenses.values()), f, indent=2)

    # -- CRUD operations ----------------------------------------------
    def add(self, expense: dict) -> dict:
        with self._lock:
            self._expenses[expense["id"]] = expense
            self._save()
        return expense

    def get_all(self) -> List[dict]:
        with self._lock:
            return list(self._expenses.values())

    def get_by_category(self, category: str) -> List[dict]:
        with self._lock:
            return [
                e for e in self._expenses.values()
                if e["category"].lower() == category.lower()
            ]

    def get(self, expense_id: str) -> Optional[dict]:
        with self._lock:
            return self._expenses.get(expense_id)

    def delete(self, expense_id: str) -> bool:
        with self._lock:
            if expense_id in self._expenses:
                del self._expenses[expense_id]
                self._save()
                return True
            return False

    def clear(self) -> None:
        """Used by tests to reset state between runs."""
        with self._lock:
            self._expenses = {}
            self._save()

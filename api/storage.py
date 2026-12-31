import sqlite3
from contextlib import closing


class ExpenseStore:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self._run(
            "CREATE TABLE IF NOT EXISTS expenses ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "description TEXT NOT NULL, "
            "amount REAL NOT NULL, "
            "category TEXT NOT NULL)"
        )

    def _run(self, sql: str, params: tuple = ()):
        with closing(sqlite3.connect(self.db_path)) as conn, conn:
            conn.row_factory = sqlite3.Row
            cur = conn.execute(sql, params)
            return [dict(row) for row in cur.fetchall()], cur.lastrowid

    def list_all(self, category: str | None = None) -> list[dict]:
        if category:
            rows, _ = self._run(
                "SELECT id, description, amount, category FROM expenses "
                "WHERE category = ? ORDER BY id",
                (category,),
            )
            return rows
        rows, _ = self._run(
            "SELECT id, description, amount, category FROM expenses ORDER BY id"
        )
        return rows

    def get_by_id(self, expense_id: int) -> dict | None:
        rows, _ = self._run(
            "SELECT id, description, amount, category FROM expenses WHERE id = ?",
            (expense_id,),
        )
        return rows[0] if rows else None

    def add(self, description: str, amount: float, category: str) -> dict:
        _, new_id = self._run(
            "INSERT INTO expenses (description, amount, category) VALUES (?, ?, ?)",
            (description, amount, category),
        )
        return {
            "id": new_id,
            "description": description,
            "amount": amount,
            "category": category,
        }

    def update(
        self, expense_id: int, description: str, amount: float, category: str
    ) -> dict | None:
        if self.get_by_id(expense_id) is None:
            return None
        self._run(
            "UPDATE expenses SET description = ?, amount = ?, category = ? WHERE id = ?",
            (description, amount, category, expense_id),
        )
        return {
            "id": expense_id,
            "description": description,
            "amount": amount,
            "category": category,
        }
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

    def list_all(self) -> list[dict]:
        rows, _ = self._run(
            "SELECT id, description, amount, category FROM expenses ORDER BY id"
        )
        return rows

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
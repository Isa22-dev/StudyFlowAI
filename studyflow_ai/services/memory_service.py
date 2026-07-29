from __future__ import annotations

from datetime import datetime


class MemoryService:
    def __init__(self, db):
        self.db = db

    def ensure_schema(self) -> None:
        with self.db._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS chat_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS student_memory (
                    key TEXT PRIMARY KEY,
                    value TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def remember_chat(self, role: str, content: str) -> None:
        self.ensure_schema()
        with self.db._connect() as conn:
            conn.execute(
                "INSERT INTO chat_history (role, content, created_at) VALUES (?, ?, ?)",
                (role, content, datetime.now().isoformat(timespec="seconds")),
            )
            conn.commit()

    def recent_chat(self, limit: int = 8) -> list[dict]:
        self.ensure_schema()
        with self.db._connect() as conn:
            rows = conn.execute(
                "SELECT role, content, created_at FROM chat_history ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return list(reversed([dict(row) for row in rows]))

    def remember_fact(self, key: str, value: str) -> None:
        self.ensure_schema()
        with self.db._connect() as conn:
            conn.execute(
                """
                INSERT INTO student_memory (key, value, updated_at)
                VALUES (?, ?, ?)
                ON CONFLICT(key) DO UPDATE SET value = excluded.value, updated_at = excluded.updated_at
                """,
                (key, value, datetime.now().isoformat(timespec="seconds")),
            )
            conn.commit()

    def facts(self) -> dict[str, str]:
        self.ensure_schema()
        with self.db._connect() as conn:
            rows = conn.execute("SELECT key, value FROM student_memory ORDER BY key").fetchall()
        return {row["key"]: row["value"] for row in rows}

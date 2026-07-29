from __future__ import annotations

from datetime import datetime, timedelta

from studyflow_ai.services.reward_service import RewardService


class FocusService:
    def __init__(self, db):
        self.db = db
        self.ensure_table()

    def ensure_table(self) -> None:
        with self.db._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS study_focus_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL DEFAULT 1,
                    subject_name TEXT NOT NULL DEFAULT 'Geral',
                    start_datetime TEXT NOT NULL,
                    end_datetime TEXT NOT NULL,
                    duration_seconds INTEGER NOT NULL,
                    duration_minutes INTEGER NOT NULL,
                    status TEXT NOT NULL DEFAULT 'completed',
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def complete_session(self, minutes: int, subject: str | None = None) -> dict:
        now = datetime.now()
        duration_seconds = max(60, minutes * 60)
        start = now - timedelta(seconds=duration_seconds)
        return self.save_session(subject or "Geral", start, now, duration_seconds)

    def save_session(
        self,
        subject_name: str,
        start_datetime: datetime,
        end_datetime: datetime,
        duration_seconds: int,
    ) -> dict:
        duration_seconds = max(0, int(duration_seconds))
        duration_minutes = max(1, duration_seconds // 60)
        xp = self.calculate_xp(duration_minutes)
        subject = (subject_name or "Geral").strip() or "Geral"
        created_at = datetime.now().isoformat(timespec="seconds")
        with self.db._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO study_focus_sessions (
                    user_id, subject_name, start_datetime, end_datetime,
                    duration_seconds, duration_minutes, status, created_at
                )
                VALUES (1, ?, ?, ?, ?, ?, 'completed', ?)
                """,
                (
                    subject,
                    start_datetime.isoformat(timespec="seconds"),
                    end_datetime.isoformat(timespec="seconds"),
                    duration_seconds,
                    duration_minutes,
                    created_at,
                ),
            )
            conn.execute(
                "INSERT INTO focus_sessions (minutes, completed, created_at) VALUES (?, 1, ?)",
                (duration_minutes, created_at),
            )
            conn.execute(
                "INSERT INTO study_sessions (subject, minutes, session_date, source) VALUES (?, ?, ?, 'modo_foco')",
                (subject, duration_minutes, end_datetime.date().isoformat()),
            )
            conn.commit()
        if xp:
            self.db.add_xp(xp, "sessão de foco", subject)
        coins = max(2, duration_minutes // 5)
        wallet = RewardService(self.db).award(coins, "moedas por foco")
        return {
            "id": cursor.lastrowid,
            "xp": xp,
            "coins": coins,
            "wallet": wallet,
            "subject": subject,
            "duration_minutes": duration_minutes,
            "duration_seconds": duration_seconds,
        }

    def calculate_xp(self, duration_minutes: int) -> int:
        if duration_minutes >= 50:
            return 60
        if duration_minutes >= 25:
            return 35
        if duration_minutes >= 15:
            return 20
        if duration_minutes >= 5:
            return 10
        return 0

    def get_history(self, limit: int = 12) -> list[dict]:
        self.ensure_table()
        with self.db._connect() as conn:
            rows = conn.execute(
                """
                SELECT id, subject_name, start_datetime, end_datetime,
                       duration_seconds, duration_minutes, status, created_at
                FROM study_focus_sessions
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return [dict(row) for row in rows]

    def subject_options(self) -> list[str]:
        with self.db._connect() as conn:
            rows = conn.execute("SELECT name FROM subjects ORDER BY name").fetchall()
        subjects = [row["name"] for row in rows]
        return subjects or ["Geral"]

    def light_session_plan(self) -> dict:
        return {"minutes": 5, "label": "Foco leve", "task": "Revise um conceito ou leia uma página."}

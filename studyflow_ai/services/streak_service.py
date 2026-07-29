from __future__ import annotations

from datetime import date, timedelta


class StreakService:
    def __init__(self, db):
        self.db = db

    def mark_study_today(self) -> int:
        today = date.today().isoformat()
        yesterday = (date.today() - timedelta(days=1)).isoformat()
        with self.db._connect() as conn:
            row = conn.execute("SELECT * FROM streaks WHERE id = 1").fetchone()
            current = row["current_streak"] if row else 0
            last = row["last_study_date"] if row else ""
            if last == today:
                return current
            current = current + 1 if last == yesterday else 1
            conn.execute(
                """
                INSERT INTO streaks (id, current_streak, last_study_date, status)
                VALUES (1, ?, ?, 'ativo')
                ON CONFLICT(id) DO UPDATE SET
                    current_streak = excluded.current_streak,
                    last_study_date = excluded.last_study_date,
                    status = 'ativo'
                """,
                (current, today),
            )
            conn.execute("UPDATE user_progress SET streak = ? WHERE id = 1", (current,))
            conn.execute("UPDATE users SET streak = ? WHERE id = 1", (current,))
            conn.commit()
        return current

    def evaluate_streak(self) -> str:
        yesterday = (date.today() - timedelta(days=1)).isoformat()
        today = date.today().isoformat()
        with self.db._connect() as conn:
            row = conn.execute("SELECT * FROM streaks WHERE id = 1").fetchone()
            if row and row["last_study_date"] not in {today, yesterday}:
                conn.execute("UPDATE streaks SET current_streak = 0, status = 'perdido' WHERE id = 1")
                conn.execute("UPDATE user_progress SET streak = 0 WHERE id = 1")
                conn.commit()
                return "perdido"
        return "ativo"

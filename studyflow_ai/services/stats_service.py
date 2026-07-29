from __future__ import annotations


class StatsService:
    def __init__(self, db):
        self.db = db

    def get_overview(self) -> dict:
        metrics = self.db.get_metrics()
        stats = self.db.get_subject_stats()
        with self.db._connect() as conn:
            minutes = conn.execute("SELECT COALESCE(SUM(minutes), 0) AS total FROM study_sessions").fetchone()["total"]
            xp_by_subject = conn.execute(
                "SELECT name, xp FROM subjects ORDER BY xp DESC"
            ).fetchall()
        ranked = sorted(
            stats,
            key=lambda row: 0 if row["total_answers"] == 0 else row["correct_answers"] / row["total_answers"],
            reverse=True,
        )
        return {
            "hours_studied": round(minutes / 60, 1),
            "accuracy": metrics["accuracy"],
            "tasks_completed": metrics["tasks_completed"],
            "strong_subjects": ranked[:3],
            "weak_subjects": list(reversed(ranked[-3:])),
            "xp_by_subject": [dict(row) for row in xp_by_subject],
            "weekly_progress": self._weekly_progress(),
        }

    def _weekly_progress(self) -> list[int]:
        with self.db._connect() as conn:
            rows = conn.execute(
                "SELECT session_date, SUM(minutes) AS minutes FROM study_sessions GROUP BY session_date ORDER BY session_date DESC LIMIT 7"
            ).fetchall()
        values = [row["minutes"] for row in rows]
        return list(reversed(values + [0] * (7 - len(values))))

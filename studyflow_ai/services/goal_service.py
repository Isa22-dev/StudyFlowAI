from __future__ import annotations

from studyflow_ai.services.xp_service import XPService


class GoalService:
    def __init__(self, db):
        self.db = db

    def get_goals(self) -> list[dict]:
        with self.db._connect() as conn:
            rows = conn.execute("SELECT * FROM goals ORDER BY id").fetchall()
        return [dict(row) for row in rows]

    def update_goal_progress(self, goal_type: str, amount: int) -> None:
        with self.db._connect() as conn:
            conn.execute(
                "UPDATE goals SET progress = MIN(progress + ?, target) WHERE goal_type = ? AND completed = 0",
                (amount, goal_type),
            )
            conn.commit()

    def complete_goal(self, goal_id: int) -> int:
        with self.db._connect() as conn:
            row = conn.execute("SELECT * FROM goals WHERE id = ?", (goal_id,)).fetchone()
            if not row or row["completed"] or row["progress"] < row["target"]:
                return 0
            conn.execute("UPDATE goals SET completed = 1 WHERE id = ?", (goal_id,))
            conn.commit()
        XPService(self.db).add_xp(row["reward_xp"], "meta concluída")
        return row["reward_xp"]

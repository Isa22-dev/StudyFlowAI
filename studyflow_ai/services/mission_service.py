from __future__ import annotations

from datetime import date

from studyflow_ai.services.xp_service import XPService


class MissionService:
    DEFAULT_MISSIONS = [
        ("Estudar 30 minutos", "Complete blocos de estudo no cronograma.", 30, 1),
        ("Concluir 1 quiz", "Finalize um quiz gamificado.", 50, 1),
        ("Revisar 3 flashcards", "Faça revisão ativa.", 45, 3),
        ("Concluir 2 tarefas", "Marque duas tarefas do cronograma.", 50, 2),
        ("Acertar 5 questões", "Treine questões e mantenha precisão.", 50, 5),
    ]

    def __init__(self, db):
        self.db = db

    def generate_daily_missions(self) -> list[dict]:
        today = date.today().isoformat()
        with self.db._connect() as conn:
            count = conn.execute("SELECT COUNT(*) AS total FROM missions WHERE mission_date = ?", (today,)).fetchone()["total"]
            if not count:
                conn.executemany(
                    """
                    INSERT INTO missions (mission_date, title, description, reward_xp, target)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    [(today, title, desc, reward, target) for title, desc, reward, target in self.DEFAULT_MISSIONS],
                )
                conn.commit()
            rows = conn.execute("SELECT * FROM missions WHERE mission_date = ? ORDER BY id", (today,)).fetchall()
        return [dict(row) for row in rows]

    def update_mission_progress(self, title: str, amount: int = 1) -> None:
        today = date.today().isoformat()
        with self.db._connect() as conn:
            conn.execute(
                """
                UPDATE missions
                SET progress = MIN(progress + ?, target)
                WHERE mission_date = ? AND title = ? AND completed = 0
                """,
                (amount, today, title),
            )
            conn.commit()

    def complete_mission(self, mission_id: int) -> int:
        with self.db._connect() as conn:
            row = conn.execute("SELECT * FROM missions WHERE id = ?", (mission_id,)).fetchone()
            if not row or row["completed"] or row["progress"] < row["target"]:
                return 0
            conn.execute("UPDATE missions SET completed = 1 WHERE id = ?", (mission_id,))
            conn.commit()
        XPService(self.db).add_xp(row["reward_xp"], "missão diária concluída")
        return row["reward_xp"]

from __future__ import annotations

from datetime import date, datetime


class PriorityService:
    def __init__(self, db):
        self.db = db

    def calculate_assessment_priority(self, assessment: dict) -> dict:
        days = self._days_until(assessment.get("exam_date", ""))
        urgency = 1 if days <= 0 else max(0.1, 1 - min(days, 30) / 30)
        difficulty = {"baixa": 0.7, "média": 1.0, "media": 1.0, "alta": 1.35}.get(
            assessment.get("difficulty", "").lower(),
            1.0,
        )
        weight = min(max(int(assessment.get("weight") or 3), 1), 5) / 5
        performance = self._subject_performance(assessment.get("subject", ""))
        available_time = self._available_time_factor()
        score = round((urgency * 0.38 + difficulty * 0.2 + (1 - performance) * 0.24 + weight * 0.18) * available_time, 2)
        label = "🔥 Alta prioridade" if score >= 0.75 else "⚠️ Média prioridade" if score >= 0.45 else "🟢 Baixa prioridade"
        reason = f"{days} dias restantes • desempenho {int(performance * 100)}% • peso {assessment.get('weight', 3)}"
        return {"score": score, "label": label, "reason": reason}

    def save_priority(self, target_type: str, target_id: int, priority: dict) -> None:
        from datetime import datetime

        with self.db._connect() as conn:
            conn.execute(
                """
                INSERT INTO priorities (target_type, target_id, score, label, reason, updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    target_type,
                    target_id,
                    priority["score"],
                    priority["label"],
                    priority["reason"],
                    datetime.now().isoformat(timespec="seconds"),
                ),
            )
            conn.commit()

    def _days_until(self, value: str) -> int:
        try:
            return (datetime.strptime(value, "%Y-%m-%d").date() - date.today()).days
        except ValueError:
            return 999

    def _subject_performance(self, subject: str) -> float:
        stats = {row["subject"]: row for row in self.db.get_subject_stats()}
        row = stats.get(subject)
        if not row or row["total_answers"] == 0:
            return 0.5
        return row["correct_answers"] / row["total_answers"]

    def _available_time_factor(self) -> float:
        prefs = self.db.get_preferences()
        daily_time = prefs.get("daily_time", "")
        if daily_time in {"30min", "30 min"}:
            return 1.15
        if daily_time in {"3h+", "Mais de 3 horas"}:
            return 0.9
        return 1.0

from __future__ import annotations

from datetime import date, datetime

from studyflow_ai.services.priority_service import PriorityService


class ExamService:
    def __init__(self, db):
        self.db = db

    def create_exam(
        self,
        subject: str,
        title: str,
        exam_date: str,
        difficulty: str,
        content: str,
        assessment_type: str = "prova",
        weight: int = 3,
    ) -> None:
        with self.db._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO exams (assessment_type, subject, title, exam_date, difficulty, weight, content)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (assessment_type, subject, title, exam_date, difficulty, weight, content),
            )
            exam_id = cursor.lastrowid
            conn.execute("INSERT OR IGNORE INTO subjects (name) VALUES (?)", (subject,))
            conn.execute(
                """
                INSERT INTO reminders (target_type, target_id, remind_at, channel, message)
                VALUES ('assessment', ?, ?, 'app', ?)
                """,
                (exam_id, exam_date, f"Sua {assessment_type} de {subject} está chegando."),
            )
            conn.commit()
        priority = PriorityService(self.db).calculate_assessment_priority(
            {
                "subject": subject,
                "exam_date": exam_date,
                "difficulty": difficulty,
                "weight": weight,
            }
        )
        PriorityService(self.db).save_priority("assessment", exam_id, priority)

    def get_upcoming_exams(self) -> list[dict]:
        with self.db._connect() as conn:
            rows = conn.execute("SELECT * FROM exams ORDER BY exam_date").fetchall()
        priority_service = PriorityService(self.db)
        return [
            dict(row) | {"priority": priority_service.calculate_assessment_priority(dict(row))["score"], "priority_label": priority_service.calculate_assessment_priority(dict(row))["label"]}
            for row in rows
        ]

    def calculate_exam_priority(self, exam: dict) -> float:
        try:
            days = (datetime.strptime(exam["exam_date"], "%Y-%m-%d").date() - date.today()).days
        except ValueError:
            days = 999
        difficulty_bonus = {"baixa": 0.8, "média": 1.1, "media": 1.1, "alta": 1.4}.get(exam["difficulty"].lower(), 1)
        urgency = 1 if days <= 0 else max(0.1, 1 - min(days, 30) / 30)
        return round(urgency * difficulty_bonus, 2)

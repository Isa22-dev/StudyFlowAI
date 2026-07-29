from __future__ import annotations

from datetime import date, datetime, timedelta


class ExamPlannerService:
    STEPS = ["teoria", "exercícios", "quiz", "revisão", "revisão final"]

    def __init__(self, db):
        self.db = db

    def create_plan(self, subject: str, exam_date: str, title: str | None = None) -> list[dict]:
        target = self._parse_date(exam_date)
        today = date.today()
        days = max((target - today).days, 1)
        total = min(max(days, 1), len(self.STEPS))
        tasks = []
        for index in range(total):
            due = today + timedelta(days=index)
            step = self.STEPS[index if total == len(self.STEPS) else min(index, len(self.STEPS) - 1)]
            tasks.append(
                {
                    "day": due.strftime("%A"),
                    "time": "19:00",
                    "subject": subject,
                    "task": f"{step.title()} para {title or 'prova'} de {subject}",
                    "task_type": step,
                    "xp_reward": 20,
                }
            )
        existing = self.db.get_schedule_tasks()
        self.db.replace_schedule(tasks + existing)
        return tasks

    def crisis_level(self, exam_date: str) -> str | None:
        days = (self._parse_date(exam_date) - date.today()).days
        if days <= 1:
            return "1 dia"
        if days <= 3:
            return "3 dias"
        if days <= 7:
            return "7 dias"
        return None

    def _parse_date(self, value: str) -> date:
        try:
            return datetime.strptime(value, "%Y-%m-%d").date()
        except ValueError:
            return date.today() + timedelta(days=7)

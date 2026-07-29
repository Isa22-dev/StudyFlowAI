from __future__ import annotations

from studyflow_ai.services.exam_service import ExamService
from studyflow_ai.services.planner import StudyPlannerService
from studyflow_ai.services.revision_service import RevisionService
from studyflow_ai.services.xp_service import XPService


class ScheduleService:
    def __init__(self, db):
        self.db = db
        self.planner = StudyPlannerService()
        self.exam_service = ExamService(db)

    def generate_weekly_schedule(self, data: dict) -> list[dict]:
        tasks = self.planner.generate_weekly_plan(data, self.db.get_subject_stats())
        tasks = self.prioritize_subjects(tasks)
        tasks = self._add_adaptive_tasks(tasks)
        self.db.replace_schedule(tasks)
        return tasks

    def prioritize_subjects(self, tasks: list[dict]) -> list[dict]:
        priorities = {exam["subject"]: exam["priority"] for exam in self.exam_service.get_upcoming_exams()}
        return sorted(tasks, key=lambda task: priorities.get(task["subject"], 0), reverse=True)

    def _add_adaptive_tasks(self, tasks: list[dict]) -> list[dict]:
        high_priority_exams = [exam for exam in self.exam_service.get_upcoming_exams() if exam["priority"] >= 0.75]
        if not high_priority_exams:
            return tasks
        next_day = tasks[0]["day"] if tasks else "Segunda"
        next_time = tasks[0]["time"] if tasks else "19:00"
        adaptive = []
        for exam in high_priority_exams:
            subject = exam["subject"]
            adaptive.extend(
                [
                    {
                        "day": next_day,
                        "time": next_time,
                        "subject": subject,
                        "task": f"Revisão intensiva para {exam['title']}",
                        "task_type": "revisão",
                        "xp_reward": 20,
                    },
                    {
                        "day": next_day,
                        "time": next_time,
                        "subject": subject,
                        "task": f"Quiz adaptativo pré-avaliação de {subject}",
                        "task_type": "quiz",
                        "xp_reward": 20,
                    },
                    {
                        "day": next_day,
                        "time": next_time,
                        "subject": subject,
                        "task": f"Sessão de foco para {subject}",
                        "task_type": "foco",
                        "xp_reward": 20,
                    },
                ]
            )
        return adaptive + tasks

    def mark_task_completed(self, task_id: int) -> int:
        tasks = self.db.get_schedule_tasks()
        task = next((item for item in tasks if item["id"] == task_id), None)
        earned = self.db.complete_task(task_id)
        if task and earned:
            XPService(self.db).add_xp(0, "automação Power Automate: tarefa sincronizada", task["subject"])
            RevisionService(self.db).create_revision(task["subject"])
        return earned

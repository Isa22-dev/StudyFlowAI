from __future__ import annotations

from datetime import date, datetime


TASK_TYPES = ["teoria", "exercícios", "revisão", "quiz"]


class StudyPlannerService:
    def generate_weekly_plan(self, data: dict, subject_stats: list[dict]) -> list[dict]:
        subjects = self._split(data["subjects"]) or ["Matemática", "Português", "Programação"]
        days = self._split(data["days"]) or ["Segunda", "Quarta", "Sexta"]
        hours = self._split(data["free_hours"]) or ["19:00"]
        exam_dates = self._parse_exam_dates(data["exam_dates"])
        block_minutes = int(data["block_minutes"])
        stats_by_subject = {row["subject"]: row for row in subject_stats}
        ranked_subjects = sorted(
            subjects,
            key=lambda subject: (
                self._days_until_exam(subject, exam_dates),
                self._performance(subject, stats_by_subject),
            ),
        )

        tasks = []
        index = 0
        for day in days:
            for hour in hours:
                subject = ranked_subjects[index % len(ranked_subjects)]
                task_type = TASK_TYPES[index % len(TASK_TYPES)]
                tasks.append(
                    {
                        "day": day,
                        "time": hour,
                        "subject": subject,
                        "task": f"Bloco de {block_minutes} min: {task_type} guiada de {subject}",
                        "task_type": task_type,
                        "xp_reward": 20,
                    }
                )
                index += 1
        return tasks

    def _split(self, value: str) -> list[str]:
        return [item.strip() for item in value.replace(";", ",").split(",") if item.strip()]

    def _parse_exam_dates(self, value: str) -> dict[str, date]:
        dates = {}
        for item in self._split(value):
            if ":" not in item:
                continue
            subject, raw_date = [part.strip() for part in item.split(":", 1)]
            try:
                dates[subject] = datetime.strptime(raw_date, "%Y-%m-%d").date()
            except ValueError:
                continue
        return dates

    def _days_until_exam(self, subject: str, exam_dates: dict[str, date]) -> int:
        exam_date = exam_dates.get(subject)
        if not exam_date:
            return 999
        return max((exam_date - date.today()).days, 0)

    def _performance(self, subject: str, stats_by_subject: dict[str, dict]) -> float:
        stats = stats_by_subject.get(subject)
        if not stats or stats["total_answers"] == 0:
            return 0.5
        return stats["correct_answers"] / stats["total_answers"]

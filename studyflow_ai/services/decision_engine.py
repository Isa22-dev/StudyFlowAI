from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime

from studyflow_ai.services.exam_service import ExamService
from studyflow_ai.services.revision_service import RevisionService


@dataclass
class AgentDecision:
    action_type: str
    summary: str
    reason: str
    payload: dict = field(default_factory=dict)
    priority: int = 1


class DecisionEngine:
    def __init__(self, db):
        self.db = db

    def observe(self) -> dict:
        exams = ExamService(self.db).get_upcoming_exams()
        today = date.today().isoformat()
        with self.db._connect() as conn:
            subjects = [dict(row) for row in conn.execute("SELECT * FROM subjects ORDER BY name").fetchall()]
            assignments = [
                dict(row)
                for row in conn.execute(
                    "SELECT * FROM assignments WHERE status != 'concluida' ORDER BY due_date"
                ).fetchall()
            ]
            goals = [dict(row) for row in conn.execute("SELECT * FROM goals ORDER BY id").fetchall()]
            missions_today = conn.execute(
                "SELECT COUNT(*) AS total FROM missions WHERE mission_date = ?",
                (today,),
            ).fetchone()["total"]
            study_inputs = conn.execute("SELECT * FROM study_inputs WHERE id = 1").fetchone()
        tasks = self.db.get_schedule_tasks()
        return {
            "today": today,
            "exams": exams,
            "subjects": subjects,
            "stats": self.db.get_subject_stats(),
            "pending_revisions": RevisionService(self.db).get_pending_revisions(),
            "pending_tasks": [task for task in tasks if not task["completed"]],
            "assignments": assignments,
            "availability": self.db.get_preferences(),
            "study_inputs": dict(study_inputs) if study_inputs else {},
            "goals": goals,
            "streak": self.db.get_progress().streak,
            "missions_today": missions_today,
            "metrics": self.db.get_metrics(),
        }

    def decide(self, observation: dict) -> list[AgentDecision]:
        decisions: list[AgentDecision] = []
        top_exam = self._next_relevant_exam(observation["exams"])
        weakest_subject = self._weakest_subject(observation["stats"], observation["subjects"])

        if observation["missions_today"] == 0:
            decisions.append(
                AgentDecision(
                    "create_daily_mission",
                    "Study criou missões diárias para manter seu ritmo.",
                    "Não havia missões para hoje.",
                    {"unique_key": observation["today"]},
                    priority=2,
                )
            )

        if top_exam:
            subject = top_exam["subject"]
            days = self._days_until(top_exam["exam_date"])
            decisions.append(
                AgentDecision(
                    "update_priority",
                    f"Study atualizou a prioridade de {subject}.",
                    f"A avaliação {top_exam['title']} está a {days} dia(s).",
                    {"exam_id": top_exam["id"], "subject": subject, "unique_key": f"exam-priority-{top_exam['id']}"},
                    priority=3,
                )
            )
            if days <= 7:
                decisions.append(
                    AgentDecision(
                        "create_alert",
                        f"Study criou alerta para sua prova de {subject}.",
                        f"A avaliação está próxima: {days} dia(s) restantes.",
                        {"exam_id": top_exam["id"], "route": "/exams", "unique_key": f"exam-alert-{top_exam['id']}"},
                        priority=3,
                    )
                )
                decisions.append(
                    AgentDecision(
                        "create_revision",
                        f"Study gerou uma revisão de {subject}.",
                        "Provas próximas pedem revisão ativa antes do treino.",
                        {"subject": subject, "unique_key": f"exam-revision-{top_exam['id']}"},
                        priority=3,
                    )
                )
            if days <= 5 and observation["study_inputs"] and observation["pending_tasks"]:
                decisions.append(
                    AgentDecision(
                        "reorganize_full_schedule",
                        f"Study reorganizou seu cronograma porque sua prova de {subject} está próxima.",
                        f"A avaliação {top_exam['title']} está a {days} dia(s) e há tarefas pendentes.",
                        {"exam_id": top_exam["id"], "subject": subject, "unique_key": f"schedule-{top_exam['id']}"},
                        priority=4,
                    )
                )

        if weakest_subject:
            subject = weakest_subject["subject"]
            decisions.append(
                AgentDecision(
                    "generate_quiz",
                    f"Study preparou um quiz adaptativo de {subject}.",
                    "Essa matéria aparece como ponto de maior atenção no desempenho.",
                    {"subject": subject, "unique_key": f"quiz-{subject}"},
                    priority=2,
                )
            )
            decisions.append(
                AgentDecision(
                    "create_revision",
                    f"Study criou uma revisão para fortalecer {subject}.",
                    "Desempenho abaixo do ideal pede repetição espaçada.",
                    {"subject": subject, "unique_key": f"weak-revision-{subject}"},
                    priority=2,
                )
            )

        if observation["pending_revisions"]:
            decisions.append(
                AgentDecision(
                    "suggest_focus",
                    "Study sugeriu um modo foco curto para zerar revisões atrasadas.",
                    f"Há {len(observation['pending_revisions'])} revisão(ões) atrasada(s).",
                    {"route": "/focus", "unique_key": "focus-revisions"},
                    priority=2,
                )
            )

        if len(observation["pending_tasks"]) >= 8:
            decisions.append(
                AgentDecision(
                    "reduce_load_suggestion",
                    "Study sugeriu reduzir a carga porque há tarefas demais abertas.",
                    f"Existem {len(observation['pending_tasks'])} tarefas pendentes.",
                    {"route": "/calendar", "unique_key": "reduce-load"},
                    priority=2,
                )
            )

        if observation["streak"] == 0:
            decisions.append(
                AgentDecision(
                    "suggest_focus",
                    "Study sugeriu foco leve para recuperar seu streak.",
                    "Seu streak está zerado e uma sessão curta já ajuda a retomar o ritmo.",
                    {"route": "/focus", "unique_key": "focus-streak"},
                    priority=2,
                )
            )

        return sorted(decisions, key=lambda item: item.priority, reverse=True)

    def _next_relevant_exam(self, exams: list[dict]) -> dict | None:
        future = [exam for exam in exams if self._days_until(exam.get("exam_date", "")) >= 0]
        if not future:
            return None
        return sorted(future, key=lambda exam: (self._days_until(exam["exam_date"]), -exam.get("priority", 0)))[0]

    def _weakest_subject(self, stats: list[dict], subjects: list[dict]) -> dict | None:
        candidates = []
        for row in stats:
            if row["total_answers"] == 0 and row["studied_minutes"] == 0:
                continue
            accuracy = 0.5 if row["total_answers"] == 0 else row["correct_answers"] / row["total_answers"]
            score = accuracy * 0.7 + min(row["studied_minutes"] / 300, 1) * 0.3
            if score < 0.65:
                candidates.append(dict(row) | {"score": score})
        if candidates:
            return sorted(candidates, key=lambda item: item["score"])[0]
        if subjects:
            return {"subject": subjects[0]["name"], "score": 0.5}
        return None

    def _days_until(self, value: str) -> int:
        try:
            return (datetime.strptime(value, "%Y-%m-%d").date() - date.today()).days
        except ValueError:
            return 999

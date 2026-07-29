from __future__ import annotations

from datetime import date, datetime

from studyflow_ai.services.email_service import EmailService
from studyflow_ai.services.exam_planner_service import ExamPlannerService
from studyflow_ai.services.exam_service import ExamService
from studyflow_ai.services.motivation_service import MotivationService
from studyflow_ai.services.notification_service import NotificationService
from studyflow_ai.services.priority_service import PriorityService
from studyflow_ai.services.revision_service import RevisionService


class AssessmentOrganizerService:
    def __init__(self, db):
        self.db = db
        self.notifications = NotificationService(db)
        self.priority_service = PriorityService(db)

    def add_exam(self, subject: str, exam_date: str, title: str | None = None, assessment_type: str = "prova") -> dict:
        title = title or f"{assessment_type.title()} de {subject}"
        ExamService(self.db).create_exam(subject, title, exam_date, "média", "Cadastrado pelo Study", assessment_type)
        exam = self._latest_exam(subject, assessment_type)
        priority = self._priority_for_date(exam_date)
        plan = ExamPlannerService(self.db).create_plan(subject, exam_date, title)
        RevisionService(self.db).create_revision(subject)
        self._create_quiz_task(subject)
        mission = MotivationService(self.db).create_micro_mission(f"Revisar {subject}")
        self._create_notifications(subject, exam_date, assessment_type, priority)
        self._prepare_email_reminder(subject, exam_date, assessment_type)
        return {
            "exam": exam,
            "priority": priority,
            "plan": plan,
            "mission": mission,
            "message": f"Pronto! Adicionei sua {assessment_type} e reorganizei seu plano de estudos.",
        }

    def add_assignment(self, subject: str, due_date: str, title: str | None = None, kind: str = "trabalho") -> dict:
        title = title or f"{kind.title()} de {subject}"
        with self.db._connect() as conn:
            cursor = conn.execute(
                "INSERT INTO assignments (title, subject, due_date, status) VALUES (?, ?, ?, 'pendente')",
                (title, subject, due_date),
            )
            assignment_id = cursor.lastrowid
            conn.execute(
                """
                INSERT INTO reminders (target_type, target_id, remind_at, channel, message)
                VALUES ('assignment', ?, ?, 'app', ?)
                """,
                (assignment_id, due_date, f"Seu {kind} de {subject} está chegando."),
            )
            conn.commit()
        priority = self._priority_for_date(due_date)
        self.notifications.create_notification(
            f"{kind.title()} de {subject} cadastrado",
            f"Entrega em {due_date}. Study criou uma revisão leve e um lembrete.",
            kind,
            priority["label"],
            "/calendar",
        )
        RevisionService(self.db).create_revision(subject)
        mission = MotivationService(self.db).create_micro_mission(f"Avançar {subject}")
        self._prepare_assignment_email(subject, due_date, kind)
        return {
            "assignment_id": assignment_id,
            "priority": priority,
            "mission": mission,
            "message": f"Pronto! Adicionei {self._article(kind)} {kind} e criei lembretes para você não perder o prazo.",
        }

    def update_exam(self, subject: str, exam_date: str) -> dict:
        with self.db._connect() as conn:
            cursor = conn.execute(
                "UPDATE exams SET exam_date = ? WHERE lower(subject) = lower(?)",
                (exam_date, subject),
            )
            conn.commit()
        if cursor.rowcount == 0:
            return self.add_exam(subject, exam_date)
        priority = self._priority_for_date(exam_date)
        plan = ExamPlannerService(self.db).create_plan(subject, exam_date, f"Prova de {subject}")
        self._create_notifications(subject, exam_date, "prova", priority)
        return {
            "updated": cursor.rowcount,
            "priority": priority,
            "plan": plan,
            "message": f"Pronto! Atualizei a prova de {subject} e reorganizei seu cronograma.",
        }

    def remove_exam(self, subject: str | None = None, confirmed: bool = False) -> int:
        if not confirmed:
            raise PermissionError("Excluir prova exige confirmação do usuário.")
        with self.db._connect() as conn:
            if subject:
                cursor = conn.execute("DELETE FROM exams WHERE lower(subject) = lower(?)", (subject,))
            else:
                cursor = conn.execute("DELETE FROM exams")
            conn.commit()
        return cursor.rowcount

    def _priority_for_date(self, value: str) -> dict:
        days = self._days_until(value)
        if days <= 1:
            return {"score": 1.0, "label": "🚨 Prioridade crítica", "days": days}
        if days <= 3:
            return {"score": 0.85, "label": "🔥 Alta prioridade", "days": days}
        if days <= 7:
            return {"score": 0.6, "label": "⚠️ Média prioridade", "days": days}
        return {"score": 0.35, "label": "🟢 Baixa prioridade", "days": days}

    def _create_notifications(self, subject: str, due_date: str, assessment_type: str, priority: dict) -> None:
        self.notifications.create_notification(
            f"{assessment_type.title()} de {subject}",
            f"Data: {due_date}. Prioridade: {priority['label']}. Study já ajustou revisões, quiz e cronograma.",
            "avaliação",
            priority["label"],
            "/notifications",
        )
        self.notifications.create_notification(
            f"Plano atualizado para {subject}",
            "Cronograma, revisões e missão diária foram ajustados automaticamente.",
            "cronograma",
            priority["label"],
            "/calendar",
        )

    def _create_quiz_task(self, subject: str) -> None:
        with self.db._connect() as conn:
            conn.execute(
                """
                INSERT INTO schedule_tasks (day, time, subject, task, task_type, xp_reward, completed)
                VALUES ('Hoje', 'Agora', ?, ?, 'quiz', 20, 0)
                """,
                (subject, f"Quiz rápido pré-prova de {subject}"),
            )
            conn.commit()

    def _prepare_email_reminder(self, subject: str, due_date: str, assessment_type: str):
        if not self._email_enabled():
            return None
        with self.db._connect() as conn:
            settings = conn.execute("SELECT email FROM user_settings WHERE user_id = 1").fetchone()
        email = settings["email"] if settings else ""
        message = f"Você tem {assessment_type} de {subject} em {due_date}. O StudyFlow AI já reorganizou seu plano."
        email_service = EmailService(self.db)
        sent = email_service.send_exam_reminder(email, subject, message)
        email_service.send_schedule_updated(email, f"Cronograma atualizado para {assessment_type} de {subject}.")
        return sent

    def _prepare_assignment_email(self, subject: str, due_date: str, kind: str):
        if not self._email_enabled():
            return None
        with self.db._connect() as conn:
            settings = conn.execute("SELECT email FROM user_settings WHERE user_id = 1").fetchone()
        email = settings["email"] if settings else ""
        return EmailService(self.db).send_assignment_reminder(email, subject, f"{kind.title()} de {subject} com prazo em {due_date}.")

    def _email_enabled(self) -> bool:
        with self.db._connect() as conn:
            row = conn.execute(
                "SELECT notifications_enabled, email_notifications_enabled FROM user_settings WHERE user_id = 1"
            ).fetchone()
        return bool(row and row["notifications_enabled"] and row["email_notifications_enabled"])

    def _latest_exam(self, subject: str, assessment_type: str) -> dict:
        with self.db._connect() as conn:
            row = conn.execute(
                """
                SELECT * FROM exams
                WHERE lower(subject) = lower(?) AND assessment_type = ?
                ORDER BY id DESC LIMIT 1
                """,
                (subject, assessment_type),
            ).fetchone()
        return dict(row) if row else {}

    def _days_until(self, value: str) -> int:
        try:
            return (datetime.strptime(value, "%Y-%m-%d").date() - date.today()).days
        except ValueError:
            return 999

    def _article(self, kind: str) -> str:
        return "sua" if kind in {"atividade", "apresentação"} else "seu"

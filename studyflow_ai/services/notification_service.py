from __future__ import annotations

from datetime import date, datetime

from studyflow_ai.services.exam_service import ExamService
from studyflow_ai.services.email_service import EmailService
from studyflow_ai.services.priority_service import PriorityService
from studyflow_ai.services.revision_service import RevisionService


class NotificationService:
    def __init__(self, db):
        self.db = db
        self.priority_service = PriorityService(db)

    def create_notification(self, title: str, message: str, category: str, priority: str, route: str) -> dict:
        with self.db._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO notifications (title, message, category, priority, route, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (title, message, category, priority, route, datetime.now().isoformat(timespec="seconds")),
            )
            conn.commit()
            notification = {
                "id": cursor.lastrowid,
                "title": title,
                "message": message,
                "category": category,
                "priority": priority,
                "route": route,
            }
        email_result = self._send_email_if_enabled(notification)
        return notification | {"email_sent": email_result.ok, "email_message": email_result.message}

    def generate_notifications(self) -> list[dict]:
        self._generate_exam_alerts()
        self._generate_revision_alerts()
        self._generate_streak_alert()
        return self.get_notifications()

    def get_notifications(self, unread_only: bool = False) -> list[dict]:
        query = "SELECT * FROM notifications"
        params = ()
        if unread_only:
            query += " WHERE read = 0"
        query += " ORDER BY id DESC LIMIT 20"
        with self.db._connect() as conn:
            rows = conn.execute(query, params).fetchall()
        return [dict(row) for row in rows]

    def unread_count(self) -> int:
        with self.db._connect() as conn:
            row = conn.execute("SELECT COUNT(*) AS total FROM notifications WHERE read = 0").fetchone()
        return row["total"]

    def mark_all_read(self) -> None:
        with self.db._connect() as conn:
            conn.execute("UPDATE notifications SET read = 1")
            conn.commit()

    def _generate_exam_alerts(self) -> None:
        for exam in ExamService(self.db).get_upcoming_exams():
            days = self._days_until(exam["exam_date"])
            if days <= 7:
                priority = self.priority_service.calculate_assessment_priority(exam)
                self._create_once(
                    f"Sua {exam.get('assessment_type', 'prova')} de {exam['subject']} está chegando!",
                    f"Study vai aumentar revisões e quizzes. {priority['reason']}",
                    "avaliação",
                    priority["label"],
                    "/exams",
                )

    def _generate_revision_alerts(self) -> None:
        pending = RevisionService(self.db).get_pending_revisions()
        if pending:
            self._create_once(
                "Revisões pendentes",
                f"Você tem {len(pending)} revisão(ões) para proteger sua memória.",
                "revisão",
                "⚠️ Média prioridade",
                "/review",
            )

    def _generate_streak_alert(self) -> None:
        progress = self.db.get_progress()
        if progress.streak == 0:
            self._create_once("Streak em risco", "Faça uma tarefa curta para retomar o ritmo.", "streak", "⚠️ Média prioridade", "/dashboard")

    def _create_once(self, title: str, message: str, category: str, priority: str, route: str) -> None:
        with self.db._connect() as conn:
            exists = conn.execute(
                "SELECT 1 FROM notifications WHERE title = ? AND date(created_at) = ?",
                (title, date.today().isoformat()),
            ).fetchone()
        if not exists:
            self.create_notification(title, message, category, priority, route)

    def _days_until(self, value: str) -> int:
        try:
            return (datetime.strptime(value, "%Y-%m-%d").date() - date.today()).days
        except ValueError:
            return 999

    def _send_email_if_enabled(self, notification: dict):
        with self.db._connect() as conn:
            row = conn.execute(
                "SELECT email, notifications_enabled, email_notifications_enabled FROM user_settings WHERE user_id = 1"
            ).fetchone()
        if not row or not row["notifications_enabled"] or not row["email_notifications_enabled"]:
            from studyflow_ai.services.email_service import EmailResult

            return EmailResult(False, "Notificações por e-mail desativadas.")
        return EmailService(self.db).send_notification_email(row["email"], notification)

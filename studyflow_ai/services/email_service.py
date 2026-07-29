from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import requests
from dotenv import find_dotenv, load_dotenv


CONFIG_MESSAGE = "Configure o webhook do Make nas configurações para ativar envios."
REQUEST_TIMEOUT_SECONDS = 15


@dataclass(frozen=True)
class EmailResult:
    ok: bool
    message: str
    status_code: int | None = None


class EmailService:
    def __init__(self, db=None):
        self.db = db

    def is_configured(self) -> bool:
        return bool(self._webhook_url())

    def send_email(self, to: str, subject: str, body: str, payload_type: str = "generic_reminder") -> EmailResult:
        to = (to or "").strip()
        subject = (subject or "StudyFlow AI").strip()
        body = (body or "").strip()
        return self.send_to_make(
            {
                "email": to,
                "to": to,
                "subject": subject,
                "body": body,
                "message": body,
                "type": payload_type,
                "source": "studyflow_ai",
            }
        )

    def send_to_make(self, payload: dict[str, Any]) -> EmailResult:
        webhook_url = self._webhook_url()
        if not webhook_url:
            return EmailResult(False, CONFIG_MESSAGE)
        if not (payload.get("to") or "").strip():
            return EmailResult(False, "Cadastre seu e-mail nas configurações para receber notificações.")

        try:
            response = requests.post(webhook_url, json=payload, timeout=REQUEST_TIMEOUT_SECONDS)
            response.raise_for_status()
        except requests.RequestException as exc:
            return EmailResult(False, f"Não consegui chamar o webhook do Make agora: {exc}")
        return EmailResult(True, "Webhook do Make enviado com sucesso.", response.status_code)

    def send_exam_reminder(self, to, exam=None, message: str | None = None) -> EmailResult:
        if isinstance(exam, dict):
            subject_name = exam.get("subject", "prova")
            exam_date = exam.get("exam_date", "data cadastrada")
            body = message or f"Sua prova de {subject_name} está chegando em {exam_date}."
        else:
            subject_name = str(exam or "prova")
            body = message or f"Sua prova de {subject_name} está chegando."
        return self.send_email(to, "⚠️ Prova próxima!", body, "exam_reminder")

    def send_schedule_summary(self, to, schedule) -> EmailResult:
        if isinstance(schedule, list):
            lines = [
                f"- {task.get('day', 'Dia')} {task.get('time', '')}: {task.get('subject', '')} - {task.get('task', '')}"
                for task in schedule[:12]
            ]
            body = "Seu cronograma atualizado:\n\n" + "\n".join(lines)
        else:
            body = str(schedule or "Seu cronograma foi atualizado pelo Study.")
        return self.send_email(to, "Cronograma atualizado", body, "schedule_summary")

    def send_notification_email(self, to, notification) -> EmailResult:
        if isinstance(notification, dict):
            title = notification.get("title", "Notificação StudyFlow AI")
            body = notification.get("message", "")
            category = notification.get("category", "notification")
        else:
            title = "Notificação StudyFlow AI"
            body = str(notification)
            category = "notification"
        return self.send_email(to, title, body, category)

    def send_revision_reminder(self, to: str, message: str) -> EmailResult:
        return self.send_email(to, "Revisão importante", message, "revision_reminder")

    def send_assignment_reminder(self, to: str, subject: str, message: str) -> EmailResult:
        return self.send_email(to, f"Atividade de {subject}", message, "assignment_reminder")

    def send_schedule_updated(self, to: str, message: str) -> EmailResult:
        return self.send_email(to, "Cronograma atualizado", message, "schedule_updated")

    def send_daily_mission(self, to: str, message: str) -> EmailResult:
        return self.send_email(to, "Missão diária", message, "daily_mission")

    def send_streak_warning(self, to: str, message: str) -> EmailResult:
        return self.send_email(to, "Streak em risco", message, "streak_warning")

    def test_connection(self, to: str = "") -> EmailResult:
        return self.send_email(
            to or self._settings_email(),
            "Teste Make - StudyFlow AI",
            "Tudo certo: o StudyFlow AI conseguiu chamar seu webhook do Make.",
            "connection_test",
        )

    def _webhook_url(self) -> str:
        if self.db:
            with self.db._connect() as conn:
                row = conn.execute("SELECT make_webhook_url FROM user_settings WHERE user_id = 1").fetchone()
            if row and row["make_webhook_url"]:
                return row["make_webhook_url"].strip()
        return self._env("MAKE_WEBHOOK_URL")

    def _settings_email(self) -> str:
        if not self.db:
            return ""
        with self.db._connect() as conn:
            row = conn.execute("SELECT email FROM user_settings WHERE user_id = 1").fetchone()
        return row["email"] if row else ""

    def _env(self, key: str) -> str:
        load_dotenv(find_dotenv(usecwd=True) or None)
        if os.getenv(key):
            return os.getenv(key, "")
        env_path = Path(".env")
        if not env_path.exists():
            return ""
        for line in env_path.read_text(encoding="utf-8").splitlines():
            if line.strip().startswith(f"{key}="):
                return line.split("=", 1)[1].strip().strip("'\"")
        return ""

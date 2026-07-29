from __future__ import annotations

from datetime import datetime, timedelta

from studyflow_ai.services.agent_memory import AgentMemory
from studyflow_ai.services.decision_engine import AgentDecision
from studyflow_ai.services.exam_service import ExamService
from studyflow_ai.services.mission_service import MissionService
from studyflow_ai.services.notification_service import NotificationService
from studyflow_ai.services.priority_service import PriorityService
from studyflow_ai.services.revision_service import RevisionService
from studyflow_ai.services.schedule_service import ScheduleService


class ActionExecutor:
    def __init__(self, db, memory: AgentMemory | None = None):
        self.db = db
        self.memory = memory or AgentMemory(db)

    def execute(self, decision: AgentDecision, status: str = "executed") -> dict:
        handler = getattr(self, f"_handle_{decision.action_type}", None)
        if not handler:
            self.memory.log_action(decision.action_type, "ignored", decision.summary, "Ação ainda não implementada.", decision.payload)
            return {"status": "ignored", "message": decision.summary}
        if self.memory.already_handled_today(decision.action_type, decision.payload.get("unique_key", "")):
            return {"status": "skipped", "message": decision.summary}
        result = handler(decision)
        logged_status = status if result.get("status") == "executed" else result.get("status", status)
        self.memory.log_action(decision.action_type, logged_status, decision.summary, decision.reason, decision.payload)
        return result

    def suggest(self, decision: AgentDecision) -> dict:
        NotificationService(self.db).create_notification(
            "Sugestão do Study",
            f"{decision.summary} {decision.reason}",
            "agente",
            "🟢 Sugestão",
            decision.payload.get("route", "/dashboard"),
        )
        self.memory.log_action(decision.action_type, "suggested", decision.summary, decision.reason, decision.payload)
        return {"status": "suggested", "message": decision.summary}

    def request_confirmation(self, decision: AgentDecision) -> dict:
        confirmation_id = self.memory.create_confirmation(
            decision.action_type,
            decision.summary,
            decision.reason,
            decision.payload,
        )
        NotificationService(self.db).create_notification(
            "Study precisa da sua confirmação",
            f"{decision.summary} Toque para aprovar ou recusar.",
            "confirmação",
            "⚠️ Confirmação",
            "/notifications",
        )
        self.memory.log_action(
            decision.action_type,
            "awaiting_confirmation",
            decision.summary,
            decision.reason,
            decision.payload | {"confirmation_id": confirmation_id},
        )
        return {"status": "awaiting_confirmation", "message": decision.summary, "confirmation_id": confirmation_id}

    def confirm(self, confirmation_id: int) -> dict:
        item = self.memory.get_confirmation(confirmation_id)
        if not item or item["status"] != "pending":
            return {"status": "missing", "message": "Confirmação não encontrada."}
        decision = AgentDecision(item["action_type"], item["summary"], item["reason"], item["payload"])
        result = self.execute(decision, status="confirmed_executed")
        self.memory.resolve_confirmation(confirmation_id, "approved")
        NotificationService(self.db).create_notification(
            "Study executou a ação aprovada",
            item["summary"],
            "agente",
            "🔥 Alta prioridade",
            "/dashboard",
        )
        return result

    def dismiss(self, confirmation_id: int) -> None:
        item = self.memory.get_confirmation(confirmation_id)
        self.memory.resolve_confirmation(confirmation_id, "dismissed")
        if item:
            self.memory.log_action(item["action_type"], "dismissed", item["summary"], item["reason"], item["payload"])

    def _handle_create_daily_mission(self, decision: AgentDecision) -> dict:
        MissionService(self.db).generate_daily_missions()
        return {"status": "executed", "message": decision.summary}

    def _handle_create_revision(self, decision: AgentDecision) -> dict:
        subject = decision.payload.get("subject")
        if not subject or self._has_open_revision(subject):
            return {"status": "skipped", "message": decision.summary}
        RevisionService(self.db).create_revision(subject)
        NotificationService(self.db).create_notification(
            "Nova revisão criada",
            decision.summary,
            "revisão",
            "⚠️ Média prioridade",
            "/review",
        )
        return {"status": "executed", "message": decision.summary}

    def _handle_update_priority(self, decision: AgentDecision) -> dict:
        exam_id = int(decision.payload.get("exam_id") or 0)
        exam = self._get_exam(exam_id)
        if not exam:
            return {"status": "skipped", "message": decision.summary}
        priority = PriorityService(self.db).calculate_assessment_priority(exam)
        PriorityService(self.db).save_priority("assessment", exam_id, priority)
        return {"status": "executed", "message": decision.summary}

    def _handle_create_reminder(self, decision: AgentDecision) -> dict:
        with self.db._connect() as conn:
            conn.execute(
                """
                INSERT INTO reminders (target_type, target_id, remind_at, channel, message)
                VALUES (?, ?, ?, 'app', ?)
                """,
                (
                    decision.payload.get("target_type", "agent"),
                    int(decision.payload.get("target_id") or 0),
                    decision.payload.get("remind_at") or (datetime.now() + timedelta(hours=2)).isoformat(timespec="seconds"),
                    decision.summary,
                ),
            )
            conn.commit()
        return {"status": "executed", "message": decision.summary}

    def _handle_create_alert(self, decision: AgentDecision) -> dict:
        NotificationService(self.db).create_notification(
            "Alerta do Study",
            decision.summary,
            "avaliação",
            "🔥 Alta prioridade",
            decision.payload.get("route", "/dashboard"),
        )
        return {"status": "executed", "message": decision.summary}

    def _handle_suggest_focus(self, decision: AgentDecision) -> dict:
        NotificationService(self.db).create_notification(
            "Modo foco sugerido",
            decision.summary,
            "foco",
            "⚠️ Média prioridade",
            "/focus",
        )
        return {"status": "executed", "message": decision.summary}

    def _handle_generate_quiz(self, decision: AgentDecision) -> dict:
        subject = decision.payload.get("subject")
        if not subject:
            return {"status": "skipped", "message": decision.summary}
        with self.db._connect() as conn:
            conn.execute(
                "INSERT INTO quizzes (subject, difficulty, created_at) VALUES (?, 'adaptativo', ?)",
                (subject, datetime.now().isoformat(timespec="seconds")),
            )
            conn.commit()
        NotificationService(self.db).create_notification("Quiz pronto", decision.summary, "quiz", "🟢 Sugestão", "/quiz")
        return {"status": "executed", "message": decision.summary}

    def _handle_reduce_load_suggestion(self, decision: AgentDecision) -> dict:
        NotificationService(self.db).create_notification(
            "Carga alta detectada",
            decision.summary,
            "cronograma",
            "⚠️ Média prioridade",
            "/calendar",
        )
        return {"status": "executed", "message": decision.summary}

    def _handle_reorganize_full_schedule(self, decision: AgentDecision) -> dict:
        with self.db._connect() as conn:
            row = conn.execute("SELECT * FROM study_inputs WHERE id = 1").fetchone()
        if not row:
            return {"status": "skipped", "message": decision.summary}
        data = dict(row)
        ScheduleService(self.db).generate_weekly_schedule(data)
        NotificationService(self.db).create_notification(
            "Cronograma reorganizado",
            decision.summary,
            "cronograma",
            "🔥 Alta prioridade",
            "/calendar",
        )
        return {"status": "executed", "message": decision.summary}

    def _get_exam(self, exam_id: int) -> dict | None:
        if not exam_id:
            return None
        with self.db._connect() as conn:
            row = conn.execute("SELECT * FROM exams WHERE id = ?", (exam_id,)).fetchone()
        return dict(row) if row else None

    def _has_open_revision(self, subject: str) -> bool:
        with self.db._connect() as conn:
            row = conn.execute(
                "SELECT 1 FROM revisions WHERE subject = ? AND completed = 0 LIMIT 1",
                (subject,),
            ).fetchone()
        return bool(row)

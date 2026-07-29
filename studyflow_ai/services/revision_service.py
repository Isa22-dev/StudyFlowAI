from __future__ import annotations

from datetime import date, timedelta

from studyflow_ai.services.xp_service import XPService


class RevisionService:
    def __init__(self, db):
        self.db = db

    def create_revision(self, subject: str) -> None:
        performance = self._subject_performance(subject)
        if performance < 0.5:
            due = date.today() + timedelta(days=1)
        elif performance < 0.75:
            due = date.today() + timedelta(days=2)
        else:
            due = date.today() + timedelta(days=4)
        with self.db._connect() as conn:
            conn.execute(
                "INSERT INTO revisions (subject, title, due_date, xp_reward) VALUES (?, ?, ?, ?)",
                (subject, f"Revisão automática de {subject}", due.isoformat(), XPService.REVISION_COMPLETED),
            )
            conn.commit()
        self._notify_revision_created(subject, due.isoformat())

    def get_pending_revisions(self) -> list[dict]:
        with self.db._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM revisions WHERE completed = 0 AND due_date <= ? ORDER BY due_date",
                (date.today().isoformat(),),
            ).fetchall()
        return [dict(row) for row in rows]

    def complete_revision(self, revision_id: int) -> int:
        with self.db._connect() as conn:
            row = conn.execute("SELECT * FROM revisions WHERE id = ?", (revision_id,)).fetchone()
            if not row or row["completed"]:
                return 0
            conn.execute("UPDATE revisions SET completed = 1 WHERE id = ?", (revision_id,))
            conn.commit()
        XPService(self.db).add_xp(row["xp_reward"], "revisão concluída", row["subject"])
        return row["xp_reward"]

    def _subject_performance(self, subject: str) -> float:
        stats = {row["subject"]: row for row in self.db.get_subject_stats()}
        row = stats.get(subject)
        if not row or row["total_answers"] == 0:
            return 0.5
        return row["correct_answers"] / row["total_answers"]

    def _notify_revision_created(self, subject: str, due_date: str) -> None:
        from studyflow_ai.services.notification_service import NotificationService

        title = f"Revisão importante de {subject}"
        with self.db._connect() as conn:
            exists = conn.execute(
                "SELECT 1 FROM notifications WHERE title = ? AND date(created_at) = ?",
                (title, date.today().isoformat()),
            ).fetchone()
        if exists:
            return
        NotificationService(self.db).create_notification(
            title,
            f"Study criou uma revisão com prazo em {due_date}.",
            "revision_reminder",
            "⚠️ Média prioridade",
            "/review",
        )

from __future__ import annotations

import json
from datetime import date, datetime


class AgentMemory:
    def __init__(self, db):
        self.db = db

    def log_action(self, action_type: str, status: str, summary: str, reason: str, payload: dict | None = None) -> None:
        with self.db._connect() as conn:
            conn.execute(
                """
                INSERT INTO agent_action_history (action_type, status, summary, reason, payload, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    action_type,
                    status,
                    summary,
                    reason,
                    json.dumps(payload or {}, ensure_ascii=False),
                    datetime.now().isoformat(timespec="seconds"),
                ),
            )
            conn.commit()

    def already_handled_today(self, action_type: str, unique_key: str = "") -> bool:
        with self.db._connect() as conn:
            rows = conn.execute(
                """
                SELECT payload FROM agent_action_history
                WHERE action_type = ? AND date(created_at) = ?
                """,
                (action_type, date.today().isoformat()),
            ).fetchall()
        if not unique_key:
            return bool(rows)
        return any(json.loads(row["payload"] or "{}").get("unique_key") == unique_key for row in rows)

    def create_confirmation(self, action_type: str, summary: str, reason: str, payload: dict | None = None) -> int:
        payload_json = json.dumps(payload or {}, ensure_ascii=False)
        with self.db._connect() as conn:
            existing = conn.execute(
                """
                SELECT id FROM agent_confirmations
                WHERE action_type = ? AND status = 'pending' AND payload = ?
                """,
                (action_type, payload_json),
            ).fetchone()
            if existing:
                return int(existing["id"])
            cursor = conn.execute(
                """
                INSERT INTO agent_confirmations (action_type, summary, reason, payload, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (action_type, summary, reason, payload_json, datetime.now().isoformat(timespec="seconds")),
            )
            conn.commit()
            return int(cursor.lastrowid)

    def get_confirmation(self, confirmation_id: int) -> dict | None:
        with self.db._connect() as conn:
            row = conn.execute("SELECT * FROM agent_confirmations WHERE id = ?", (confirmation_id,)).fetchone()
        if not row:
            return None
        item = dict(row)
        item["payload"] = json.loads(item.get("payload") or "{}")
        return item

    def resolve_confirmation(self, confirmation_id: int, status: str) -> None:
        with self.db._connect() as conn:
            conn.execute(
                """
                UPDATE agent_confirmations
                SET status = ?, resolved_at = ?
                WHERE id = ?
                """,
                (status, datetime.now().isoformat(timespec="seconds"), confirmation_id),
            )
            conn.commit()

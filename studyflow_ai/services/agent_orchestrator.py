from __future__ import annotations

from studyflow_ai.services.action_executor import ActionExecutor
from studyflow_ai.services.agent_memory import AgentMemory
from studyflow_ai.services.autonomy_rules import AutonomyRules
from studyflow_ai.services.decision_engine import DecisionEngine


class AgentOrchestrator:
    def __init__(self, db):
        self.db = db
        self.rules = AutonomyRules()
        self.memory = AgentMemory(db)
        self.engine = DecisionEngine(db)
        self.executor = ActionExecutor(db, self.memory)

    def run_cycle(self) -> dict:
        observation = self.engine.observe()
        mode = self._autonomy_mode()
        decisions = self.engine.decide(observation)
        results = []
        for decision in decisions[:6]:
            if self.memory.already_handled_today(decision.action_type, decision.payload.get("unique_key", "")):
                continue
            if self.rules.should_execute(mode, decision.action_type):
                results.append(self.executor.execute(decision))
            elif self.rules.should_create_confirmation(mode, decision.action_type):
                results.append(self.executor.request_confirmation(decision))
            elif self.rules.should_only_suggest(mode, decision.action_type):
                results.append(self.executor.suggest(decision))
        return {
            "mode": mode,
            "observed": observation,
            "decisions": decisions,
            "results": results,
            "confirmation_message": self._confirmation_message(results),
        }

    def approve_confirmation(self, confirmation_id: int) -> dict:
        return self.executor.confirm(confirmation_id)

    def dismiss_confirmation(self, confirmation_id: int) -> None:
        self.executor.dismiss(confirmation_id)

    def pending_confirmations(self) -> list[dict]:
        with self.db._connect() as conn:
            rows = conn.execute(
                """
                SELECT * FROM agent_confirmations
                WHERE status = 'pending'
                ORDER BY id DESC
                """
            ).fetchall()
        return [dict(row) for row in rows]

    def _autonomy_mode(self) -> str:
        with self.db._connect() as conn:
            row = conn.execute("SELECT autonomy_mode FROM user_settings WHERE user_id = 1").fetchone()
        return self.rules.normalize_mode(row["autonomy_mode"] if row else None)

    def _confirmation_message(self, results: list[dict]) -> str:
        executed = [result["message"] for result in results if result.get("status") in {"executed", "awaiting_confirmation"}]
        return executed[0] if executed else ""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from studyflow_ai.services.agent_service import AgentResult, AgentService


ChatRole = Literal["system", "user", "assistant"]


@dataclass(frozen=True)
class ChatMessage:
    role: ChatRole
    content: str


class AIChatService:
    """Chat adapter for the Study agent."""

    system_prompt = (
        "Você é o Study, agente de IA do StudyFlow AI. "
        "Você é um tutor inteligente, técnico quando necessário e simples quando solicitado. "
        "Você também pode ajudar a organizar o app do aluno, sugerindo ou executando ações como criar cronogramas, "
        "adicionar matérias, remover matérias, criar quizzes, revisões e missões. "
        "Sempre responda em português do Brasil."
    )

    def __init__(self, db=None, profile_state=None):
        self.agent = AgentService(db, profile_state) if db else None
        self.pending_action: dict | None = None
        self.last_result: AgentResult | None = None

    def build_openai_messages(self, history: list[ChatMessage]) -> list[dict[str, str]]:
        """Return a payload shape compatible with OpenAI chat-style APIs."""
        return [
            {"role": "system", "content": self.system_prompt},
            *[
                {"role": message.role, "content": message.content}
                for message in history
                if message.role in {"user", "assistant"}
            ],
        ]

    def generate_reply(self, user_message: str, history: list[ChatMessage], db=None) -> ChatMessage:
        if not self.agent and db:
            self.agent = AgentService(db)
        if not self.agent:
            return ChatMessage(role="assistant", content="Me diga o que você quer estudar e eu monto um caminho rápido.")

        clean_message, mode = self._extract_mode(user_message)
        self.agent.preferred_mode = mode
        result = self.agent.process(clean_message, self.pending_action)
        self.last_result = result
        self.pending_action = result.pending_action if result.requires_confirmation else None
        return ChatMessage(role="assistant", content=result.response)

    def _extract_mode(self, message: str) -> tuple[str, str]:
        marker = "\n\nModo preferido:"
        if marker not in message:
            return message, "simples"
        text, mode = message.split(marker, 1)
        return text.strip(), mode.strip() or "simples"

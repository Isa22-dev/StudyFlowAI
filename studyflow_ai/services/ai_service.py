from __future__ import annotations

from studyflow_ai.services.generative_ai import AIConfigurationError, AIRequestError, GenerativeAIService


class AIService:
    STUDY_AGENT_PROMPT = (
        "Você é o Study, mentor inteligente do StudyFlow AI. "
        "Você ajuda estudantes de forma emocional, técnica e adaptativa. "
        "Você consegue organizar estudos, ensinar conteúdos, motivar, criar cronogramas e adaptar dificuldade conforme evolução do aluno. "
        "Sempre responda em português do Brasil. "
        "Se o usuário pedir algo simples, explique de forma curta e clara. "
        "Se pedir algo técnico, explique com precisão e detalhes. "
        "Quando executar uma ação, confirme claramente o que foi feito."
    )

    def __init__(self, db=None):
        self.ai = GenerativeAIService()
        self.db = db

    def generate_quiz(self, prompt: str) -> str:
        return self.ai.generate("quiz", prompt)

    def generate_summary(self, prompt: str) -> str:
        return self.ai.generate("resumo", prompt)

    def generate_flashcards(self, prompt: str) -> str:
        return self.ai.generate("flashcards", prompt)

    def generate_study_plan(self, prompt: str) -> str:
        return self.ai.generate("plano", prompt)

    def explain_content(self, prompt: str) -> str:
        return self.ai.generate("explicar", prompt)

    def generate_agent_reply(self, prompt: str) -> str:
        return self.ai.generate_with_instructions(self.STUDY_AGENT_PROMPT, prompt)

    def friendly_config_error(self) -> str:
        return (
            "Ainda não encontrei sua chave de IA. "
            "No .env, use OPENAI_API_KEY=sk-... ou GROQ_API_KEY=gsk_..."
        )

    def friendly_api_error(self, error: AIRequestError) -> str:
        return f"Não consegui usar a OpenAI agora: {error}"

    def personalized_reply(self, prompt: str) -> str:
        if not self.db:
            return self.explain_content(prompt)
        stats = self.db.get_subject_stats()
        weak = sorted(
            stats,
            key=lambda row: 0.5 if row["total_answers"] == 0 else row["correct_answers"] / row["total_answers"],
        )
        exams = []
        try:
            from studyflow_ai.services.exam_service import ExamService

            exams = ExamService(self.db).get_upcoming_exams()
        except Exception:
            exams = []
        weak_subject = weak[0]["subject"] if weak else "sua matéria mais difícil"
        exam_hint = f" e tem {exams[0]['assessment_type']} de {exams[0]['subject']} chegando" if exams else ""
        return (
            f"Você está com atenção especial em {weak_subject}{exam_hint}. "
            f"Vamos transformar isso em um passo pequeno: revisar conceito, resolver 3 questões e criar 2 flashcards. "
            f"Pedido: {prompt}"
        )


__all__ = ["AIService", "AIConfigurationError", "AIRequestError"]

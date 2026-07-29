from __future__ import annotations


class TeachingService:
    def build_prompt(self, message: str, mode: str, context: dict) -> str:
        return (
            "Atue como professor particular do aluno.\n"
            f"Modo: {mode}.\n"
            "Ensine passo a passo, faça uma pergunta curta ao final e esteja pronto para corrigir a resposta.\n"
            f"Contexto do aluno: {context}\n\n"
            f"Pedido: {message}"
        )

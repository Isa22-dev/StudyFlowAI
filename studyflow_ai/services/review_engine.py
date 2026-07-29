from __future__ import annotations

from datetime import date, timedelta


class ReviewEngine:
    def next_review_date(self, ease: str) -> str:
        normalized = ease.lower()
        if normalized == "fácil":
            return (date.today() + timedelta(days=3)).isoformat()
        if normalized == "médio":
            return (date.today() + timedelta(days=1)).isoformat()
        return date.today().isoformat()

    def generate_flashcards(self, subject: str) -> list[dict]:
        return [
            {
                "subject": subject,
                "front": f"Explique o conceito central de {subject}.",
                "back": f"Descreva a ideia, dê um exemplo e resolva uma questão curta sobre {subject}.",
            },
            {
                "subject": subject,
                "front": f"Qual erro comum aparece em {subject}?",
                "back": "Confundir definição com exemplo. Revise a definição e aplique em um exercício.",
            },
        ]

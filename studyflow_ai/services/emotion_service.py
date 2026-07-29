from __future__ import annotations

import unicodedata


class EmotionService:
    EMOTIONS = {
        "cansaco": {"cansado", "cansada", "exausto", "exausta", "sem energia", "sono"},
        "ansiedade": {"ansioso", "ansiosa", "nervoso", "nervosa", "medo", "preocupado", "preocupada"},
        "procrastinacao": {"procrastinando", "enrolando", "nao consigo começar", "não consigo começar", "travado", "travada"},
        "motivacao_alta": {"animado", "animada", "motivado", "motivada", "bora", "quero estudar"},
        "desanimo": {"desanimado", "desanimada", "sem motivacao", "sem motivação", "nao consigo estudar", "não consigo estudar"},
        "sobrecarga": {"sobrecarregado", "sobrecarregada", "muita coisa", "caos", "perdido", "perdida"},
    }

    def detect(self, text: str) -> dict:
        normalized = self._normalize(text)
        for emotion, keywords in self.EMOTIONS.items():
            if any(self._normalize(keyword) in normalized for keyword in keywords):
                return {"emotion": emotion, "confidence": 0.85}
        return {"emotion": "neutro", "confidence": 0.3}

    def _normalize(self, value: str) -> str:
        normalized = unicodedata.normalize("NFKD", value.lower())
        return "".join(char for char in normalized if not unicodedata.combining(char))

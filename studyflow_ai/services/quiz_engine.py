from __future__ import annotations


QUESTION_BANK = {
    "Matemática": [
        ("Qual é o resultado de 8 x 7?", ["54", "56", "64", "48"], 1, 1),
        ("Uma função do 1º grau tem forma:", ["ax+b", "ax²+b", "a/b", "√x"], 0, 2),
        ("Se f(x)=2x+3, f(5) vale:", ["10", "11", "13", "15"], 2, 2),
    ],
    "Programação": [
        ("O que é uma variável?", ["Um dado nomeado", "Um erro", "Um app", "Um servidor"], 0, 1),
        ("Qual estrutura repete comandos?", ["if", "for", "print", "return"], 1, 2),
        ("Complexidade O(n) indica:", ["constante", "linear", "quadrática", "aleatória"], 1, 3),
    ],
    "Biologia": [
        ("Onde fica o DNA em células eucarióticas?", ["Núcleo", "Parede", "Ribossomo", "Vacúolo"], 0, 1),
        ("Fotossíntese produz principalmente:", ["Glicose e oxigênio", "CO2", "Proteína", "Ácido"], 0, 2),
    ],
}

FALLBACK_SUBJECT = "Programação"


class QuizEngine:
    def build_quiz(self, subject: str, difficulty_level: int) -> list[dict]:
        questions = QUESTION_BANK.get(subject) or QUESTION_BANK[FALLBACK_SUBJECT]
        selected = [q for q in questions if q[3] <= difficulty_level] or questions[:1]
        return [
            {"question": q, "options": options, "correct": correct, "difficulty": difficulty}
            for q, options, correct, difficulty in selected[:3]
        ]

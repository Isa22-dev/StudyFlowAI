from __future__ import annotations

from datetime import date


class MotivationService:
    def __init__(self, db):
        self.db = db

    def support_message(self, emotion: str) -> str:
        messages = {
            "cansaco": "Tudo bem. Hoje a meta pode ser leve: uma revisão curta, sem cobrança pesada.",
            "ansiedade": "Vamos transformar ansiedade em ordem: um passo pequeno, depois outro. Eu organizo contigo.",
            "procrastinacao": "Começa por 5 minutos. A missão é abrir o material e fazer só o primeiro movimento.",
            "desanimo": "Você não precisa vencer o dia inteiro agora. Só precisa vencer os próximos 5 minutos.",
            "sobrecarga": "Vamos organizar o caos: escolher uma prioridade, uma tarefa pequena e uma pausa real.",
            "motivacao_alta": "Boa energia. Vou aproveitar isso com um bloco mais desafiador e feedback rápido.",
        }
        return messages.get(emotion, "Estou contigo. Vamos escolher o próximo passo mais útil agora.")

    def create_micro_mission(self, subject: str = "Revisão leve") -> dict:
        title = f"Micro missão: {subject}"
        description = "Estude por 5 minutos ou revise um único conceito."
        with self.db._connect() as conn:
            cursor = conn.execute(
                "INSERT INTO missions (mission_date, title, description, reward_xp, target) VALUES (?, ?, ?, ?, ?)",
                (date.today().isoformat(), title, description, 10, 1),
            )
            conn.execute(
                """
                INSERT INTO schedule_tasks (day, time, subject, task, task_type, xp_reward, completed)
                VALUES (?, ?, ?, ?, ?, ?, 0)
                """,
                ("Hoje", "Agora", subject, description, "micro missão", 10),
            )
            conn.commit()
        return {"id": cursor.lastrowid, "title": title, "description": description, "reward_xp": 10}

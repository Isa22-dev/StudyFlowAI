from __future__ import annotations


class RewardService:
    def __init__(self, db):
        self.db = db

    def ensure_schema(self) -> None:
        with self.db._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS wallet (
                    user_id INTEGER PRIMARY KEY DEFAULT 1,
                    coins INTEGER NOT NULL DEFAULT 0,
                    title TEXT NOT NULL DEFAULT 'Aprendiz em foco'
                )
                """
            )
            conn.execute("INSERT OR IGNORE INTO wallet (user_id, coins) VALUES (1, 0)")
            conn.commit()

    def award(self, coins: int, reason: str = "recompensa") -> dict:
        self.ensure_schema()
        with self.db._connect() as conn:
            conn.execute("UPDATE wallet SET coins = coins + ? WHERE user_id = 1", (coins,))
            row = conn.execute("SELECT coins, title FROM wallet WHERE user_id = 1").fetchone()
            conn.commit()
        return dict(row)

    def avatar_stage(self) -> dict:
        progress = self.db.get_progress()
        glow = "intenso" if progress.streak >= 7 else "suave"
        accessory = "coroa neon" if progress.level >= 10 else "mochila lavanda" if progress.level >= 5 else "cachecol azul"
        return {"glow": glow, "accessory": accessory, "level": progress.level}

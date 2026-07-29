from __future__ import annotations


class AuthService:
    def __init__(self, db):
        self.db = db

    def register(self, username: str, email: str, password: str) -> bool:
        if not username.strip() or not email.strip() or not password.strip():
            return False
        with self.db._connect() as conn:
            exists = conn.execute("SELECT 1 FROM users WHERE email = ?", (email,)).fetchone()
            if exists:
                return False
            conn.execute(
                """
                INSERT INTO users (username, email, password, level, xp, xp_next, streak)
                VALUES (?, ?, ?, 1, 0, 1000, 0)
                """,
                (username, email, password),
            )
            conn.execute(
                """
                UPDATE user_progress
                SET username = ?, level = 1, xp = 0, xp_next = 1000, streak = 0
                WHERE id = 1
                """,
                (username,),
            )
            conn.execute(
                """
                INSERT INTO user_settings (user_id, display_name, email)
                VALUES (1, ?, ?)
                ON CONFLICT(user_id) DO UPDATE SET display_name = excluded.display_name, email = excluded.email
                """,
                (username, email),
            )
            conn.commit()
        return True

    def login(self, email: str, password: str) -> bool:
        with self.db._connect() as conn:
            row = conn.execute("SELECT * FROM users WHERE email = ? AND password = ?", (email, password)).fetchone()
        return bool(row)

    def ensure_guest(self) -> None:
        with self.db._connect() as conn:
            row = conn.execute("SELECT email FROM users WHERE id = 1").fetchone()
            if row and not row["email"]:
                conn.execute("UPDATE users SET email = 'bella@studyflow.local', password = '1234' WHERE id = 1")
                conn.commit()

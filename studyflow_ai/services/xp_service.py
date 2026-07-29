from __future__ import annotations


class XPService:
    TASK_COMPLETED = 20
    EASY_QUESTION = 10
    MEDIUM_QUESTION = 20
    HARD_QUESTION = 30
    DAILY_MISSION = 50
    REVISION_COMPLETED = 15

    def __init__(self, db):
        self.db = db

    def add_xp(self, amount: int, reason: str, subject: str | None = None):
        return self.db.add_xp(amount, reason, subject)

    def calculate_level(self, xp: int, xp_next: int, level: int) -> tuple[int, int, int]:
        while xp >= xp_next:
            xp -= xp_next
            level += 1
            xp_next = int(xp_next * 1.18)
        return level, xp, xp_next

    def get_user_progress(self):
        return self.db.get_progress()

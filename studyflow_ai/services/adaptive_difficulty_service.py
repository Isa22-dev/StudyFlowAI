from __future__ import annotations


class AdaptiveDifficultyService:
    def __init__(self, db):
        self.db = db

    def weak_subjects(self) -> list[dict]:
        weak = []
        for row in self.db.get_subject_stats():
            accuracy = 1 if row["total_answers"] == 0 else row["correct_answers"] / row["total_answers"]
            if accuracy < 0.6 or row["difficulty_level"] >= 3:
                weak.append(dict(row) | {"accuracy": accuracy})
        return sorted(weak, key=lambda item: (item["accuracy"], -item["difficulty_level"]))

    def best_next_subject(self, exams: list[dict], revisions: list[dict]) -> str:
        if revisions:
            return revisions[0]["subject"]
        urgent = sorted(exams, key=lambda exam: exam.get("priority", 0), reverse=True)
        if urgent:
            return urgent[0]["subject"]
        weak = self.weak_subjects()
        if weak:
            return weak[0]["subject"]
        stats = self.db.get_subject_stats()
        return stats[0]["subject"] if stats else "Matemática"

    def raise_priority(self, subject: str) -> None:
        with self.db._connect() as conn:
            conn.execute("INSERT OR IGNORE INTO subject_stats (subject) VALUES (?)", (subject,))
            conn.execute("UPDATE subject_stats SET difficulty_level = 3 WHERE subject = ?", (subject,))
            conn.commit()

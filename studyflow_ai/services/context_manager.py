from __future__ import annotations

from studyflow_ai.services.adaptive_difficulty_service import AdaptiveDifficultyService
from studyflow_ai.services.exam_service import ExamService
from studyflow_ai.services.memory_service import MemoryService
from studyflow_ai.services.revision_service import RevisionService


class ContextManager:
    def __init__(self, db, profile_state=None):
        self.db = db
        self.profile_state = profile_state
        self.memory = MemoryService(db)

    def build(self) -> dict:
        progress = self.db.get_progress()
        exams = self._safe(lambda: ExamService(self.db).get_upcoming_exams(), [])
        revisions = self._safe(lambda: RevisionService(self.db).get_pending_revisions(), [])
        weak = self._safe(lambda: AdaptiveDifficultyService(self.db).weak_subjects(), [])
        return {
            "aluno": {"nome": progress.username, "nivel": progress.level, "xp": progress.xp, "streak": progress.streak},
            "materias": self._subjects(),
            "provas": exams[:6],
            "revisoes": revisions[:6],
            "cronograma": self._safe(self.db.get_schedule_tasks, [])[:10],
            "metas": self._goals(),
            "desempenho": self._safe(self.db.get_subject_stats, [])[:8],
            "materias_fracas": weak[:4],
            "metricas": self._safe(self.db.get_metrics, {}),
            "preferencias": self._safe(self.db.get_preferences, {}),
            "memoria_longa": self.memory.facts(),
            "historico_chat": self.memory.recent_chat(6),
        }

    def _subjects(self) -> list[dict]:
        with self.db._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS profile_subjects (
                    name TEXT PRIMARY KEY,
                    plan TEXT NOT NULL DEFAULT '',
                    level TEXT NOT NULL DEFAULT 'Ensino Médio',
                    progress REAL NOT NULL DEFAULT 0,
                    xp INTEGER NOT NULL DEFAULT 0
                )
                """
            )
            rows = conn.execute("SELECT name, plan, level, progress, xp FROM profile_subjects ORDER BY name").fetchall()
        if rows:
            return [dict(row) for row in rows]
        if not self.profile_state:
            return []
        return [{"name": name, "plan": self.profile_state.subject_plans.get(name, ""), "level": self.profile_state.subject_levels.get(name, "Ensino Médio")} for name in self.profile_state.selected_subjects]

    def _goals(self) -> list[dict]:
        with self.db._connect() as conn:
            return [dict(row) for row in conn.execute("SELECT * FROM goals ORDER BY id").fetchall()]

    def _safe(self, func, default):
        try:
            return func()
        except Exception:
            return default

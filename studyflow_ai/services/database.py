from __future__ import annotations

import sqlite3
from datetime import date
from pathlib import Path

from studyflow_ai.database.schema import run_safe_migrations
from studyflow_ai.models import UserProgress


class DatabaseService:
    def __init__(self):
        self.db_path = Path("studyflow.db")

    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def initialize(self):
        with self._connect() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS user_progress (
                    id INTEGER PRIMARY KEY,
                    username TEXT NOT NULL,
                    level INTEGER NOT NULL,
                    xp INTEGER NOT NULL,
                    xp_next INTEGER NOT NULL,
                    streak INTEGER NOT NULL
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY,
                    username TEXT NOT NULL,
                    email TEXT NOT NULL DEFAULT '',
                    password TEXT NOT NULL DEFAULT '',
                    avatar TEXT NOT NULL DEFAULT 'study',
                    level INTEGER NOT NULL DEFAULT 1,
                    xp INTEGER NOT NULL DEFAULT 0,
                    xp_next INTEGER NOT NULL DEFAULT 1000,
                    streak INTEGER NOT NULL DEFAULT 0
                )
                """
            )
            run_safe_migrations(cursor)
            cursor.execute(
                """
                INSERT INTO users (id, username, level, xp, xp_next, streak)
                SELECT 1, username, level, xp, xp_next, streak FROM user_progress WHERE id = 1
                ON CONFLICT(id) DO NOTHING
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS subjects (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    xp INTEGER NOT NULL DEFAULT 0,
                    level INTEGER NOT NULL DEFAULT 1,
                    performance REAL NOT NULL DEFAULT 0.5
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS exams (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    assessment_type TEXT NOT NULL DEFAULT 'prova',
                    subject TEXT NOT NULL,
                    title TEXT NOT NULL,
                    exam_date TEXT NOT NULL,
                    difficulty TEXT NOT NULL,
                    weight INTEGER NOT NULL DEFAULT 3,
                    content TEXT NOT NULL
                )
                """
            )
            run_safe_migrations(cursor)
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS study_tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    day TEXT NOT NULL,
                    time TEXT NOT NULL,
                    subject TEXT NOT NULL,
                    task TEXT NOT NULL,
                    task_type TEXT NOT NULL,
                    xp_reward INTEGER NOT NULL DEFAULT 20,
                    completed INTEGER NOT NULL DEFAULT 0
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS quizzes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    subject TEXT NOT NULL,
                    difficulty TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS quiz_attempts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    subject TEXT NOT NULL,
                    difficulty TEXT NOT NULL,
                    correct INTEGER NOT NULL,
                    xp_earned INTEGER NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS revisions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    subject TEXT NOT NULL,
                    title TEXT NOT NULL,
                    due_date TEXT NOT NULL,
                    completed INTEGER NOT NULL DEFAULT 0,
                    xp_reward INTEGER NOT NULL DEFAULT 15
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS missions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    mission_date TEXT NOT NULL,
                    title TEXT NOT NULL,
                    description TEXT NOT NULL,
                    reward_xp INTEGER NOT NULL,
                    progress INTEGER NOT NULL DEFAULT 0,
                    target INTEGER NOT NULL,
                    completed INTEGER NOT NULL DEFAULT 0
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS xp_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL DEFAULT 1,
                    subject TEXT,
                    amount INTEGER NOT NULL,
                    reason TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS user_preferences (
                    id INTEGER PRIMARY KEY,
                    goal TEXT NOT NULL DEFAULT '',
                    daily_time TEXT NOT NULL DEFAULT '',
                    available_days TEXT NOT NULL DEFAULT '',
                    day_offs TEXT NOT NULL DEFAULT '',
                    unavailable_days TEXT NOT NULL DEFAULT '',
                    subjects TEXT NOT NULL DEFAULT '',
                    biggest_challenge TEXT NOT NULL DEFAULT '',
                    onboarded INTEGER NOT NULL DEFAULT 0
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS achievements (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    code TEXT NOT NULL UNIQUE,
                    title TEXT NOT NULL,
                    description TEXT NOT NULL,
                    icon TEXT NOT NULL,
                    unlocked INTEGER NOT NULL DEFAULT 0
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS focus_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    minutes INTEGER NOT NULL,
                    completed INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS study_focus_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL DEFAULT 1,
                    subject_name TEXT NOT NULL DEFAULT 'Geral',
                    start_datetime TEXT NOT NULL,
                    end_datetime TEXT NOT NULL,
                    duration_seconds INTEGER NOT NULL,
                    duration_minutes INTEGER NOT NULL,
                    status TEXT NOT NULL DEFAULT 'completed',
                    created_at TEXT NOT NULL
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS notifications (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    message TEXT NOT NULL,
                    category TEXT NOT NULL,
                    priority TEXT NOT NULL,
                    route TEXT NOT NULL DEFAULT '/dashboard',
                    read INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS user_settings (
                    user_id INTEGER PRIMARY KEY DEFAULT 1,
                    display_name TEXT NOT NULL DEFAULT 'Bella',
                    email TEXT NOT NULL DEFAULT '',
                    avatar TEXT NOT NULL DEFAULT 'study',
                    daily_goal_minutes INTEGER NOT NULL DEFAULT 30,
                    notifications_enabled INTEGER NOT NULL DEFAULT 1,
                    email_notifications_enabled INTEGER NOT NULL DEFAULT 0,
                    autonomy_mode TEXT NOT NULL DEFAULT 'assistido',
                    make_webhook_url TEXT NOT NULL DEFAULT '',
                    theme TEXT NOT NULL DEFAULT 'dark_neon'
                )
                """
            )
            run_safe_migrations(cursor)
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS assignments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    subject TEXT NOT NULL,
                    due_date TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'pendente'
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS goals (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    goal_type TEXT NOT NULL,
                    title TEXT NOT NULL,
                    target INTEGER NOT NULL,
                    progress INTEGER NOT NULL DEFAULT 0,
                    reward_xp INTEGER NOT NULL DEFAULT 25,
                    completed INTEGER NOT NULL DEFAULT 0
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS streaks (
                    id INTEGER PRIMARY KEY,
                    current_streak INTEGER NOT NULL DEFAULT 0,
                    last_study_date TEXT NOT NULL DEFAULT '',
                    status TEXT NOT NULL DEFAULT 'ativo'
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS study_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    subject TEXT,
                    minutes INTEGER NOT NULL,
                    session_date TEXT NOT NULL,
                    source TEXT NOT NULL
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS exports (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    export_type TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS priorities (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    target_type TEXT NOT NULL,
                    target_id INTEGER NOT NULL,
                    score REAL NOT NULL,
                    label TEXT NOT NULL,
                    reason TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS reminders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    target_type TEXT NOT NULL,
                    target_id INTEGER NOT NULL,
                    remind_at TEXT NOT NULL,
                    channel TEXT NOT NULL DEFAULT 'app',
                    sent INTEGER NOT NULL DEFAULT 0,
                    message TEXT NOT NULL
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS agent_action_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    action_type TEXT NOT NULL,
                    status TEXT NOT NULL,
                    summary TEXT NOT NULL,
                    reason TEXT NOT NULL,
                    payload TEXT NOT NULL DEFAULT '{}',
                    created_at TEXT NOT NULL
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS agent_confirmations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    action_type TEXT NOT NULL,
                    summary TEXT NOT NULL,
                    reason TEXT NOT NULL,
                    payload TEXT NOT NULL DEFAULT '{}',
                    status TEXT NOT NULL DEFAULT 'pending',
                    created_at TEXT NOT NULL,
                    resolved_at TEXT NOT NULL DEFAULT ''
                )
                """
            )
            cursor.execute(
                """
                INSERT INTO user_progress (id, username, level, xp, xp_next, streak)
                SELECT 1, 'Bella', 7, 1420, 2000, 5
                WHERE NOT EXISTS (SELECT 1 FROM user_progress WHERE id = 1)
                """
            )
            cursor.execute(
                """
                INSERT INTO users (id, username, level, xp, xp_next, streak)
                SELECT 1, username, level, xp, xp_next, streak FROM user_progress WHERE id = 1
                ON CONFLICT(id) DO NOTHING
                """
            )
            cursor.execute(
                """
                INSERT INTO user_settings (user_id, display_name)
                SELECT 1, username FROM user_progress WHERE id = 1
                ON CONFLICT(user_id) DO NOTHING
                """
            )
            cursor.execute(
                """
                INSERT INTO streaks (id, current_streak, last_study_date, status)
                SELECT 1, streak, '', 'ativo' FROM user_progress WHERE id = 1
                ON CONFLICT(id) DO NOTHING
                """
            )
            if cursor.execute("SELECT COUNT(*) AS total FROM goals").fetchone()["total"] == 0:
                cursor.executemany(
                    """
                    INSERT INTO goals (goal_type, title, target, reward_xp)
                    VALUES (?, ?, ?, ?)
                    """,
                    [
                        ("daily_time", "Estudar 30 minutos hoje", 30, 25),
                        ("weekly_hours", "Completar 5 horas na semana", 300, 50),
                        ("questions", "Acertar 10 questões", 10, 35),
                        ("revisions", "Concluir 5 revisões", 5, 35),
                    ],
                )
            cursor.executemany(
                """
                INSERT INTO achievements (code, title, description, icon)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(code) DO NOTHING
                """,
                [
                    ("streak_7", "7 dias seguidos", "Mantenha uma semana de consistência.", "🔥"),
                    ("math_master", "Mestre da Matemática", "Evolua sua performance em Matemática.", "🏆"),
                    ("questions_100", "100 questões respondidas", "Treine com intensidade.", "⚡"),
                    ("review_king", "Rei da Revisão", "Complete revisões e flashcards.", "🧠"),
                ],
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS study_inputs (
                    id INTEGER PRIMARY KEY,
                    subjects TEXT NOT NULL,
                    days TEXT NOT NULL,
                    free_hours TEXT NOT NULL,
                    difficulty TEXT NOT NULL,
                    exam_dates TEXT NOT NULL,
                    block_minutes INTEGER NOT NULL
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS schedule_tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    day TEXT NOT NULL,
                    time TEXT NOT NULL,
                    subject TEXT NOT NULL,
                    task TEXT NOT NULL,
                    task_type TEXT NOT NULL,
                    xp_reward INTEGER NOT NULL,
                    completed INTEGER NOT NULL DEFAULT 0
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS subject_stats (
                    subject TEXT PRIMARY KEY,
                    studied_minutes INTEGER NOT NULL DEFAULT 0,
                    correct_answers INTEGER NOT NULL DEFAULT 0,
                    total_answers INTEGER NOT NULL DEFAULT 0,
                    tasks_completed INTEGER NOT NULL DEFAULT 0,
                    difficulty_level INTEGER NOT NULL DEFAULT 2
                )
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS flashcards (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    subject TEXT NOT NULL,
                    front TEXT NOT NULL,
                    back TEXT NOT NULL,
                    due_date TEXT NOT NULL,
                    ease TEXT NOT NULL DEFAULT 'médio'
                )
                """
            )
            conn.commit()

    def is_onboarded(self) -> bool:
        with self._connect() as conn:
            row = conn.execute("SELECT onboarded FROM user_preferences WHERE id = 1").fetchone()
        return bool(row and row["onboarded"])

    def save_preferences(self, data: dict) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO user_preferences (
                    id, goal, daily_time, available_days, day_offs, unavailable_days,
                    subjects, biggest_challenge, onboarded
                )
                VALUES (1, ?, ?, ?, ?, ?, ?, ?, 1)
                ON CONFLICT(id) DO UPDATE SET
                    goal = excluded.goal,
                    daily_time = excluded.daily_time,
                    available_days = excluded.available_days,
                    day_offs = excluded.day_offs,
                    unavailable_days = excluded.unavailable_days,
                    subjects = excluded.subjects,
                    biggest_challenge = excluded.biggest_challenge,
                    onboarded = 1
                """,
                (
                    data.get("goal", ""),
                    data.get("daily_time", ""),
                    data.get("available_days", ""),
                    data.get("day_offs", ""),
                    data.get("unavailable_days", ""),
                    data.get("subjects", ""),
                    data.get("biggest_challenge", ""),
                ),
            )
            conn.commit()

    def get_preferences(self) -> dict:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM user_preferences WHERE id = 1").fetchone()
        return dict(row) if row else {}

    def complete_focus_session(self, minutes: int) -> None:
        from datetime import datetime

        with self._connect() as conn:
            conn.execute(
                "INSERT INTO focus_sessions (minutes, completed, created_at) VALUES (?, 1, ?)",
                (minutes, datetime.now().isoformat(timespec="seconds")),
            )
            conn.commit()
        self.add_xp(max(10, minutes), "sessão de foco")

    def get_achievements(self) -> list[dict]:
        self.evaluate_achievements()
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM achievements ORDER BY id").fetchall()
        return [dict(row) for row in rows]

    def unlock_achievement(self, code: str) -> None:
        with self._connect() as conn:
            conn.execute("UPDATE achievements SET unlocked = 1 WHERE code = ?", (code,))
            conn.commit()

    def evaluate_achievements(self) -> None:
        progress = self.get_progress()
        metrics = self.get_metrics()
        with self._connect() as conn:
            attempts = conn.execute("SELECT COUNT(*) AS total FROM quiz_attempts").fetchone()["total"]
            revisions = conn.execute("SELECT COUNT(*) AS total FROM revisions WHERE completed = 1").fetchone()["total"]
        if progress.streak >= 7:
            self.unlock_achievement("streak_7")
        if attempts >= 100:
            self.unlock_achievement("questions_100")
        if revisions >= 10:
            self.unlock_achievement("review_king")
        if metrics["accuracy"] >= 0.8 and any(row["subject"] == "Matemática" for row in self.get_subject_stats()):
            self.unlock_achievement("math_master")

    def get_progress(self) -> UserProgress:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT username, level, xp, xp_next, streak FROM user_progress WHERE id = 1"
            ).fetchone()
        return UserProgress(*row)

    def add_xp(self, amount: int, reason: str = "ganho manual", subject: str | None = None) -> UserProgress:
        from datetime import datetime

        with self._connect() as conn:
            row = conn.execute("SELECT xp, xp_next, level FROM user_progress WHERE id = 1").fetchone()
            xp = row["xp"] + amount
            xp_next = row["xp_next"]
            level = row["level"]
            while xp >= xp_next:
                xp -= xp_next
                level += 1
                xp_next = int(xp_next * 1.18)
            conn.execute("UPDATE user_progress SET xp = ?, xp_next = ?, level = ? WHERE id = 1", (xp, xp_next, level))
            conn.execute("UPDATE users SET xp = ?, xp_next = ?, level = ? WHERE id = 1", (xp, xp_next, level))
            if subject:
                self._ensure_subject_catalog(conn, subject)
                conn.execute("UPDATE subjects SET xp = xp + ? WHERE name = ?", (amount, subject))
            conn.execute(
                "INSERT INTO xp_history (subject, amount, reason, created_at) VALUES (?, ?, ?, ?)",
                (subject, amount, reason, datetime.now().isoformat(timespec="seconds")),
            )
            conn.commit()
        return self.get_progress()

    def save_study_inputs(self, data: dict) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM study_inputs")
            conn.execute(
                """
                INSERT INTO study_inputs (id, subjects, days, free_hours, difficulty, exam_dates, block_minutes)
                VALUES (1, ?, ?, ?, ?, ?, ?)
                """,
                (
                    data["subjects"],
                    data["days"],
                    data["free_hours"],
                    data["difficulty"],
                    data["exam_dates"],
                    data["block_minutes"],
                ),
            )
            conn.commit()

    def replace_schedule(self, tasks: list[dict]) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM schedule_tasks")
            conn.execute("DELETE FROM study_tasks")
            conn.executemany(
                """
                INSERT INTO schedule_tasks (day, time, subject, task, task_type, xp_reward, completed)
                VALUES (?, ?, ?, ?, ?, ?, 0)
                """,
                [(t["day"], t["time"], t["subject"], t["task"], t["task_type"], t["xp_reward"]) for t in tasks],
            )
            conn.executemany(
                """
                INSERT INTO study_tasks (day, time, subject, task, task_type, xp_reward, completed)
                VALUES (?, ?, ?, ?, ?, ?, 0)
                """,
                [(t["day"], t["time"], t["subject"], t["task"], t["task_type"], t["xp_reward"]) for t in tasks],
            )
            for task in tasks:
                self._ensure_subject(conn, task["subject"])
                self._ensure_subject_catalog(conn, task["subject"])
            conn.commit()

    def get_schedule_tasks(self) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT id, day, time, subject, task, task_type, xp_reward, completed FROM schedule_tasks ORDER BY id"
            ).fetchall()
        return [dict(row) for row in rows]

    def complete_task(self, task_id: int) -> int:
        with self._connect() as conn:
            task = conn.execute("SELECT * FROM schedule_tasks WHERE id = ?", (task_id,)).fetchone()
            if not task or task["completed"]:
                return 0
            conn.execute("UPDATE schedule_tasks SET completed = 1 WHERE id = ?", (task_id,))
            conn.execute(
                """
                UPDATE study_tasks
                SET completed = 1
                WHERE id = (SELECT MIN(id) FROM study_tasks WHERE day = ? AND time = ? AND subject = ? AND completed = 0)
                """,
                (task["day"], task["time"], task["subject"]),
            )
            self._ensure_subject(conn, task["subject"])
            conn.execute(
                """
                UPDATE subject_stats
                SET tasks_completed = tasks_completed + 1,
                    studied_minutes = studied_minutes + 25
                WHERE subject = ?
                """,
                (task["subject"],),
            )
            conn.execute(
                "INSERT INTO study_sessions (subject, minutes, session_date, source) VALUES (?, 25, ?, 'tarefa')",
                (task["subject"], date.today().isoformat()),
            )
            conn.commit()
        self.add_xp(task["xp_reward"], "tarefa concluída", task["subject"])
        return task["xp_reward"]

    def record_quiz_answer(self, subject: str, correct: bool) -> None:
        with self._connect() as conn:
            self._ensure_subject(conn, subject)
            self._ensure_subject_catalog(conn, subject)
            current_difficulty = conn.execute(
                "SELECT difficulty_level FROM subject_stats WHERE subject = ?",
                (subject,),
            ).fetchone()["difficulty_level"]
            difficulty_name = {1: "fácil", 2: "média", 3: "difícil"}.get(current_difficulty, "média")
            xp = 0
            if correct:
                xp = {"fácil": 10, "média": 20, "difícil": 30}[difficulty_name]
            conn.execute(
                """
                UPDATE subject_stats
                SET correct_answers = correct_answers + ?,
                    total_answers = total_answers + 1,
                    difficulty_level = CASE
                        WHEN (? = 1 AND difficulty_level < 3) THEN difficulty_level + 1
                        WHEN (? = 0 AND difficulty_level > 1) THEN difficulty_level - 1
                        ELSE difficulty_level
                    END
                WHERE subject = ?
                """,
                (1 if correct else 0, 1 if correct else 0, 1 if correct else 0, subject),
            )
            conn.execute(
                "INSERT INTO quiz_attempts (subject, difficulty, correct, xp_earned, created_at) VALUES (?, ?, ?, ?, ?)",
                (subject, difficulty_name, 1 if correct else 0, xp, date.today().isoformat()),
            )
            conn.commit()
        if correct:
            self.add_xp(xp, f"questão {difficulty_name} correta", subject)

    def get_subject_stats(self) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM subject_stats ORDER BY subject").fetchall()
        return [dict(row) for row in rows]

    def get_metrics(self) -> dict:
        tasks = self.get_schedule_tasks()
        stats = self.get_subject_stats()
        total_answers = sum(row["total_answers"] for row in stats)
        correct_answers = sum(row["correct_answers"] for row in stats)
        return {
            "subjects_studied": len([row for row in stats if row["studied_minutes"] > 0 or row["total_answers"] > 0]),
            "accuracy": 0 if total_answers == 0 else correct_answers / total_answers,
            "tasks_completed": len([task for task in tasks if task["completed"]]),
            "total_tasks": len(tasks),
        }

    def seed_flashcards(self) -> None:
        cards = [
            ("Matemática", "O que é função?", "Uma relação que associa cada entrada a uma única saída."),
            ("Programação", "O que é algoritmo?", "Uma sequência finita de passos para resolver um problema."),
            ("Biologia", "Qual a função do DNA?", "Armazenar informações genéticas."),
        ]
        with self._connect() as conn:
            count = conn.execute("SELECT COUNT(*) AS total FROM flashcards").fetchone()["total"]
            if count:
                return
            conn.executemany(
                "INSERT INTO flashcards (subject, front, back, due_date, ease) VALUES (?, ?, ?, ?, 'médio')",
                [(subject, front, back, date.today().isoformat()) for subject, front, back in cards],
            )
            conn.commit()

    def get_due_flashcards(self) -> list[dict]:
        self.seed_flashcards()
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT id, subject, front, back, due_date, ease FROM flashcards WHERE due_date <= ? ORDER BY id",
                (date.today().isoformat(),),
            ).fetchall()
        return [dict(row) for row in rows]

    def review_flashcard(self, card_id: int, ease: str, next_date: str) -> None:
        with self._connect() as conn:
            conn.execute("UPDATE flashcards SET ease = ?, due_date = ? WHERE id = ?", (ease, next_date, card_id))
            conn.commit()

    def _ensure_subject_catalog(self, conn: sqlite3.Connection, subject: str) -> None:
        conn.execute("INSERT OR IGNORE INTO subjects (name) VALUES (?)", (subject,))

    def _ensure_subject(self, conn: sqlite3.Connection, subject: str) -> None:
        conn.execute(
            "INSERT OR IGNORE INTO subject_stats (subject) VALUES (?)",
            (subject,),
        )

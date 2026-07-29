from __future__ import annotations

import sqlite3


SCHEMA_MIGRATIONS = [
    "ALTER TABLE users ADD COLUMN email TEXT NOT NULL DEFAULT ''",
    "ALTER TABLE users ADD COLUMN password TEXT NOT NULL DEFAULT ''",
    "ALTER TABLE users ADD COLUMN avatar TEXT NOT NULL DEFAULT 'study'",
    "ALTER TABLE exams ADD COLUMN assessment_type TEXT NOT NULL DEFAULT 'prova'",
    "ALTER TABLE exams ADD COLUMN weight INTEGER NOT NULL DEFAULT 3",
    "ALTER TABLE user_settings ADD COLUMN email_notifications_enabled INTEGER NOT NULL DEFAULT 0",
    "ALTER TABLE user_settings ADD COLUMN autonomy_mode TEXT NOT NULL DEFAULT 'assistido'",
    "ALTER TABLE user_settings ADD COLUMN make_webhook_url TEXT NOT NULL DEFAULT ''",
]


def run_safe_migrations(cursor: sqlite3.Cursor) -> None:
    for statement in SCHEMA_MIGRATIONS:
        try:
            cursor.execute(statement)
        except sqlite3.OperationalError:
            pass

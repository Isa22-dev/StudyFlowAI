from __future__ import annotations

import flet as ft

from studyflow_ai.core.router import AppRouter
from studyflow_ai.core.theme import build_theme
from studyflow_ai.services.database import DatabaseService
from studyflow_ai.theme.colors import apply_theme


class StudyFlowApp:
    def __init__(self, page: ft.Page):
        self.page = page
        self.db = DatabaseService()
        self.router = AppRouter(page=self.page, db=self.db)

    def bootstrap(self) -> None:
        self._setup_page()
        self.db.initialize()
        apply_theme(self.page, self._saved_theme(), update=False)
        self.router.go("/splash")

    def _setup_page(self) -> None:
        self.page.title = "StudyFlow AI"
        self.page.theme_mode = ft.ThemeMode.DARK
        self.page.theme = build_theme()
        self.page.padding = 0
        self.page.bgcolor = "#0B0F1A"
        self.page.window_min_width = 390
        self.page.window_min_height = 844
        self.page.fonts = {
            "Primary": "https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap",
            "Mono": "https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600&display=swap",
        }
        self.page.window_bgcolor = "#0B0F1A"

    def _saved_theme(self) -> str:
        with self.db._connect() as conn:
            row = conn.execute("SELECT theme FROM user_settings WHERE user_id = 1").fetchone()
        return row["theme"] if row and row["theme"] else "dark_neon"

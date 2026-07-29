from __future__ import annotations

import flet as ft


class BaseScreen:
    route = "/"
    title = "StudyFlow AI"

    def __init__(self, page: ft.Page, router, db):
        self.page = page
        self.router = router
        self.db = db

    def build(self) -> ft.View:
        raise NotImplementedError

    def on_mount(self) -> None:
        """Runs after the view is added to the page and page.update() has completed."""

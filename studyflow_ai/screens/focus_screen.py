from __future__ import annotations

from datetime import datetime

import flet as ft

from studyflow_ai.components import FocusTimerModal, scaffold, study_bubble
from studyflow_ai.core.constants import Colors, Radius, Shadows, Spacing, Typography
from studyflow_ai.screens.base import BaseScreen
from studyflow_ai.services.focus_service import FocusService


class FocusScreen(BaseScreen):
    route = "/focus"

    def __init__(self, page: ft.Page, router, db):
        super().__init__(page, router, db)
        self.focus_service = FocusService(db)
        self.history_column = ft.Column(spacing=Spacing.MD)
        self.feedback = ft.Text("", style=Typography.CAPTION)

    def build(self) -> ft.View:
        self._refresh_history()
        content = ft.ListView(
            expand=True,
            spacing=16,
            padding=20,
            auto_scroll=False,
            controls=[
                study_bubble("Quando você abre o Modo Foco, eu conto o tempo e salvo sua sessão direitinho."),
                self._focus_launcher(),
                self.feedback,
                ft.Container(
                    padding=Spacing.LG,
                    border_radius=Radius.LG,
                    bgcolor=Colors.SURFACE,
                    border=ft.border.all(1, Colors.BORDER),
                    content=ft.Column(
                        spacing=Spacing.MD,
                        controls=[
                            ft.Text("Histórico de Foco", style=Typography.SUBTITLE),
                            self.history_column,
                        ],
                    ),
                ),
            ],
        )
        return scaffold("Modo Foco", self.route, content, self.router)

    def _focus_launcher(self) -> ft.Container:
        return ft.Container(
            padding=Spacing.XL,
            border_radius=Radius.XL,
            gradient=ft.LinearGradient(colors=["#211A3D", "#11182D"]),
            border=ft.border.all(1, Colors.LAVENDER),
            shadow=Shadows.ELEVATED,
            content=ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=Spacing.MD,
                controls=[
                    ft.Icon(ft.Icons.TIMER_ROUNDED, size=58, color=Colors.LAVENDER),
                    ft.Text("Modo Foco", size=24, weight=ft.FontWeight.W_800),
                    ft.Text(
                        "Abra o cronômetro, escolha a matéria e finalize quando terminar para ganhar XP.",
                        color=Colors.TEXT_MUTED,
                        text_align=ft.TextAlign.CENTER,
                    ),
                    ft.ElevatedButton(
                        "Modo Foco",
                        icon=ft.Icons.PLAY_CIRCLE_ROUNDED,
                        bgcolor=Colors.NEON_PURPLE,
                        on_click=self._open_focus_modal,
                    ),
                ],
            ),
        )

    def _open_focus_modal(self, _event) -> None:
        FocusTimerModal(self.page, self.db, on_saved=self._on_focus_saved).open()

    def _on_focus_saved(self, result: dict) -> None:
        self.feedback.value = f"Sessão salva em {result['subject']}: +{result['xp']} XP."
        self.feedback.color = Colors.SUCCESS
        self._refresh_history()

    def _refresh_history(self) -> None:
        sessions = self.focus_service.get_history()
        self.history_column.controls = [self._history_card(session) for session in sessions] or [
            ft.Container(
                padding=Spacing.LG,
                border_radius=Radius.LG,
                bgcolor=Colors.CARD,
                content=ft.Text("Nenhuma sessão registrada ainda.", color=Colors.TEXT_MUTED),
            )
        ]

    def _history_card(self, session: dict) -> ft.Container:
        start = self._parse_datetime(session["start_datetime"])
        end = self._parse_datetime(session["end_datetime"])
        duration = self._format_duration(session["duration_seconds"])
        return ft.Container(
            padding=Spacing.MD,
            border_radius=Radius.LG,
            bgcolor=Colors.CARD,
            border=ft.border.all(1, Colors.BORDER),
            content=ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Column(
                        spacing=4,
                        controls=[
                            ft.Text(session["subject_name"], weight=ft.FontWeight.W_800),
                            ft.Text(start.strftime("%d/%m/%Y"), style=Typography.CAPTION),
                        ],
                    ),
                    ft.Column(
                        horizontal_alignment=ft.CrossAxisAlignment.END,
                        spacing=4,
                        controls=[
                            ft.Text(duration, color=Colors.LAVENDER, weight=ft.FontWeight.W_800),
                            ft.Text(f"{start.strftime('%H:%M')} - {end.strftime('%H:%M')}", style=Typography.CAPTION),
                        ],
                    ),
                ],
            ),
        )

    def _parse_datetime(self, value: str) -> datetime:
        try:
            return datetime.fromisoformat(value)
        except ValueError:
            return datetime.now()

    def _format_duration(self, seconds: int) -> str:
        minutes = seconds // 60
        remaining_seconds = seconds % 60
        if minutes >= 60:
            hours = minutes // 60
            minutes = minutes % 60
            return f"{hours}h {minutes:02d}min"
        return f"{minutes:02d}:{remaining_seconds:02d}"

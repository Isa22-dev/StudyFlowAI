from __future__ import annotations

import asyncio
from datetime import datetime
from typing import Callable

import flet as ft

from studyflow_ai.components.animations import xp_snackbar
from studyflow_ai.core.constants import Colors, Radius, Shadows, Spacing, Typography
from studyflow_ai.services.focus_service import FocusService


class FocusTimerModal:
    def __init__(self, page: ft.Page, db, on_saved: Callable[[dict], None] | None = None, subject: str | None = None):
        self.page = page
        self.db = db
        self.focus_service = FocusService(db)
        self.on_saved = on_saved
        self.subject = subject or self._default_subject()
        self.running = False
        self.started = False
        self.closed = False
        self.elapsed_seconds = 0
        self.start_datetime: datetime | None = None
        self.dialog: ft.AlertDialog | None = None

    def open(self) -> None:
        subjects = self.focus_service.subject_options()
        if self.subject not in subjects:
            subjects = [self.subject, *subjects]
        self.subject_dropdown = ft.Dropdown(
            label="Matéria selecionada",
            value=self.subject,
            options=[ft.dropdown.Option(subject) for subject in subjects],
            border_radius=14,
            width=300,
        )
        self.timer_text = ft.Text("00:00", size=50, weight=ft.FontWeight.W_800, color=Colors.LAVENDER)
        self.status_text = ft.Text("Study está aqui: um bloco de cada vez.", style=Typography.CAPTION, text_align=ft.TextAlign.CENTER)
        self.start_button = ft.ElevatedButton("Iniciar", icon=ft.Icons.PLAY_ARROW_ROUNDED, on_click=self._start)
        self.pause_button = ft.OutlinedButton("Pausar", icon=ft.Icons.PAUSE_ROUNDED, on_click=self._pause, disabled=True)
        self.finish_button = ft.ElevatedButton("Finalizar", icon=ft.Icons.CHECK_CIRCLE_ROUNDED, on_click=self._finish, disabled=True)

        self.dialog = ft.AlertDialog(
            modal=True,
            bgcolor=Colors.SURFACE,
            title=ft.Text("Modo Foco", style=Typography.SUBTITLE),
            content=ft.Container(
                width=360,
                padding=Spacing.MD,
                border_radius=Radius.LG,
                bgcolor="#11182D",
                border=ft.border.all(1, Colors.LAVENDER),
                shadow=Shadows.ELEVATED,
                content=ft.Column(
                    tight=True,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=Spacing.MD,
                    controls=[
                        ft.Icon(ft.Icons.TIMER_ROUNDED, size=42, color=Colors.LAVENDER),
                        self.subject_dropdown,
                        self.timer_text,
                        self.status_text,
                        ft.Row(
                            alignment=ft.MainAxisAlignment.CENTER,
                            wrap=True,
                            spacing=Spacing.SM,
                            controls=[self.start_button, self.pause_button, self.finish_button],
                        ),
                    ],
                ),
            ),
            actions=[
                ft.TextButton("Cancelar/Fechar", on_click=self._close),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        if self.dialog not in self.page.overlay:
            self.page.overlay.append(self.dialog)
        self.dialog.open = True
        self.page.update()

    def _start(self, _event) -> None:
        if not self.started:
            self.started = True
            self.start_datetime = datetime.now()
            self.subject_dropdown.disabled = True
        self.running = True
        self.start_button.disabled = True
        self.pause_button.disabled = False
        self.finish_button.disabled = False
        self.status_text.value = "Respira. Study segura o relógio, você segura a atenção."
        self.page.update()
        self.page.run_task(self._tick)

    def _pause(self, _event) -> None:
        self.running = False
        self.start_button.text = "Retomar"
        self.start_button.disabled = False
        self.pause_button.disabled = True
        self.status_text.value = "Pausa curta registrada. Quando quiser, retoma daqui."
        self.page.update()

    def _finish(self, _event) -> None:
        if not self.started:
            self._close(_event)
            return
        self.running = False
        end_datetime = datetime.now()
        result = self.focus_service.save_session(
            self.subject_dropdown.value or "Geral",
            self.start_datetime or end_datetime,
            end_datetime,
            self.elapsed_seconds,
        )
        self.page.snack_bar = xp_snackbar(f"Sessão salva! Você ganhou +{result['xp']} XP.")
        self.page.snack_bar.open = True
        self._close(_event, update=False)
        if self.on_saved:
            self.on_saved(result)
        self.page.update()

    def _close(self, _event, update: bool = True) -> None:
        self.running = False
        self.closed = True
        if self.dialog:
            self.dialog.open = False
        if update:
            self.page.update()

    async def _tick(self) -> None:
        while self.running and not self.closed:
            await asyncio.sleep(1)
            if not self.running or self.closed:
                break
            self.elapsed_seconds += 1
            self.timer_text.value = self._format_time(self.elapsed_seconds)
            try:
                self.timer_text.update()
            except RuntimeError as exc:
                if "Control must be added to the page first" not in str(exc):
                    raise

    def _format_time(self, seconds: int) -> str:
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        remaining_seconds = seconds % 60
        if hours:
            return f"{hours:02d}:{minutes:02d}:{remaining_seconds:02d}"
        return f"{minutes:02d}:{remaining_seconds:02d}"

    def _default_subject(self) -> str:
        subjects = self.focus_service.subject_options()
        return subjects[0] if subjects else "Geral"

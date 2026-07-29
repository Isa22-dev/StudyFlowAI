from __future__ import annotations

import flet as ft

from studyflow_ai.components import EmptyStateCard, ProgressCard, scaffold, study_bubble
from studyflow_ai.core.constants import Colors, Radius, Spacing, Typography
from studyflow_ai.screens.base import BaseScreen
from studyflow_ai.services.stats_service import StatsService


class StatsScreen(BaseScreen):
    route = "/stats"

    def build(self) -> ft.View:
        data = StatsService(self.db).get_overview()
        controls = [
            study_bubble("Estou analisando seu desempenho para encontrar o próximo melhor passo."),
            self._metric_row(data),
            ft.Text("Evolução semanal", style=Typography.SUBTITLE),
            self._weekly_chart(data["weekly_progress"]),
            ft.Text("XP por matéria", style=Typography.SUBTITLE),
            *self._xp_cards(data["xp_by_subject"]),
        ]
        content = ft.ListView(expand=True, spacing=16, padding=20, auto_scroll=False, controls=controls)
        return scaffold("Estatísticas", self.route, content, self.router)

    def _metric_row(self, data: dict) -> ft.ResponsiveRow:
        return ft.ResponsiveRow(
            controls=[
                ft.Container(col={"xs": 6}, content=ProgressCard("Horas", min(data["hours_studied"] / 10, 1), f"{data['hours_studied']}h estudadas")),
                ft.Container(col={"xs": 6}, content=ProgressCard("Acerto", data["accuracy"], f"{int(data['accuracy'] * 100)}%")),
                ft.Container(col={"xs": 6}, content=ProgressCard("Tarefas", min(data["tasks_completed"] / 10, 1), f"{data['tasks_completed']} concluídas")),
            ]
        )

    def _weekly_chart(self, values: list[int]) -> ft.Container:
        max_value = max(values or [1]) or 1
        return ft.Container(
            padding=Spacing.LG,
            border_radius=Radius.LG,
            bgcolor=Colors.SURFACE,
            border=ft.border.all(1, Colors.BORDER),
            content=ft.Row(
                vertical_alignment=ft.CrossAxisAlignment.END,
                spacing=Spacing.SM,
                controls=[
                    ft.Container(width=26, height=max(12, 120 * value / max_value), border_radius=8, bgcolor=Colors.NEON_BLUE)
                    for value in values
                ],
            ),
        )

    def _xp_cards(self, rows: list[dict]) -> list[ft.Control]:
        if not rows:
            return [EmptyStateCard("Ainda não há XP por matéria.")]
        return [ProgressCard(row["name"], min(row["xp"] / 1000, 1), f"{row['xp']} XP") for row in rows]

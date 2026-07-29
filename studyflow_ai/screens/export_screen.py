from __future__ import annotations

import flet as ft

from studyflow_ai.components import scaffold, study_bubble
from studyflow_ai.core.constants import Spacing, Typography
from studyflow_ai.screens.base import BaseScreen
from studyflow_ai.services.export_service import ExportService


class ExportScreen(BaseScreen):
    route = "/export"

    def build(self) -> ft.View:
        self.feedback = ft.Text("", style=Typography.CAPTION)
        content = ft.ListView(
            expand=True,
            spacing=16,
            padding=20,
            auto_scroll=False,
            controls=[
                study_bubble("Excel Online fica simulado aqui: gero CSV agora e deixo PDF/Excel para a próxima etapa."),
                ft.ElevatedButton("Exportar cronograma CSV", icon=ft.Icons.TABLE_CHART_ROUNDED, on_click=self._schedule),
                ft.ElevatedButton("Exportar desempenho CSV", icon=ft.Icons.INSIGHTS_ROUNDED, on_click=self._performance),
                ft.ElevatedButton("Exportar relatório", icon=ft.Icons.IOS_SHARE_ROUNDED, on_click=self._report),
                self.feedback,
            ],
        )
        return scaffold("Exportação", self.route, content, self.router)

    def _schedule(self, _):
        self.feedback.value = f"Arquivo criado: {ExportService(self.db).export_schedule_csv()}"
        self.page.update()

    def _performance(self, _):
        self.feedback.value = f"Arquivo criado: {ExportService(self.db).export_performance_csv()}"
        self.page.update()

    def _report(self, _):
        self.feedback.value = f"Relatório criado: {ExportService(self.db).export_full_report()}"
        self.page.update()

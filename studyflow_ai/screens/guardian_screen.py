from __future__ import annotations

import flet as ft

from studyflow_ai.components import NeonCard, scaffold, study_bubble
from studyflow_ai.core.constants import Spacing, Typography
from studyflow_ai.screens.base import BaseScreen
from studyflow_ai.services.exam_service import ExamService
from studyflow_ai.services.stats_service import StatsService


class GuardianScreen(BaseScreen):
    route = "/guardian"

    def build(self) -> ft.View:
        stats = StatsService(self.db).get_overview()
        exams = ExamService(self.db).get_upcoming_exams()
        content = ft.ListView(
            expand=True,
            spacing=16,
            padding=20,
            auto_scroll=False,
            controls=[
                study_bubble("Área simulada para professor ou responsável acompanhar evolução."),
                ft.ResponsiveRow(
                    controls=[
                        ft.Container(col={"xs": 6}, content=NeonCard("Horas", f"{stats['hours_studied']}h", "Estudadas")),
                        ft.Container(col={"xs": 6}, content=NeonCard("Acerto", f"{int(stats['accuracy'] * 100)}%", "Quiz")),
                        ft.Container(col={"xs": 6}, content=NeonCard("Tarefas", str(stats["tasks_completed"]), "Concluídas")),
                    ]
                ),
                ft.Text("Provas próximas", style=Typography.SUBTITLE),
                *[ft.Text(f"{exam['subject']} • {exam['title']} • {exam['exam_date']}") for exam in exams[:5]],
                ft.ElevatedButton("Gerar relatório simples", icon=ft.Icons.DESCRIPTION_ROUNDED, on_click=lambda e: self.router.go("/export")),
            ],
        )
        return scaffold("Responsável", self.route, content, self.router)

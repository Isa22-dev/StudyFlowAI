from __future__ import annotations

import flet as ft

from studyflow_ai.components import mascot_card, scaffold
from studyflow_ai.core.constants import Colors, Radius, Spacing, Typography
from studyflow_ai.screens.base import BaseScreen
from studyflow_ai.services.exam_service import ExamService


class ExamsScreen(BaseScreen):
    route = "/exams"

    def __init__(self, page: ft.Page, router, db):
        super().__init__(page, router, db)
        self.exam_service = ExamService(db)
        self.exams_column = ft.Column(spacing=Spacing.MD)
        self.feedback = ft.Text("", style=Typography.CAPTION)

    def build(self) -> ft.View:
        self.assessment_type = ft.Dropdown(
            label="Tipo",
            value="prova",
            options=[ft.dropdown.Option("prova"), ft.dropdown.Option("trabalho"), ft.dropdown.Option("atividade"), ft.dropdown.Option("simulado")],
            border_radius=14,
        )
        self.subject = ft.TextField(label="Matéria", value="Matemática", border_radius=14)
        self.title = ft.TextField(label="Título", value="Prova bimestral", border_radius=14)
        self.exam_date = ft.TextField(label="Data (AAAA-MM-DD)", value="2026-06-05", border_radius=14)
        self.difficulty = ft.Dropdown(
            label="Dificuldade percebida",
            value="alta",
            options=[ft.dropdown.Option("baixa"), ft.dropdown.Option("média"), ft.dropdown.Option("alta")],
            border_radius=14,
        )
        self.weight = ft.Dropdown(
            label="Peso/importância",
            value="3",
            options=[ft.dropdown.Option(str(value)) for value in range(1, 6)],
            border_radius=14,
        )
        self.content = ft.TextField(label="Descrição / conteúdo cobrado", value="Funções, equações e gráficos", border_radius=14, multiline=True)
        self._refresh_exams()

        content = ft.ListView(
            expand=True,
            spacing=16,
            padding=20,
            auto_scroll=False,
            controls=[
                mascot_card("Provas próximas aumentam a prioridade automaticamente no cronograma."),
                self._form(),
                self.feedback,
                ft.Text("Lembretes de provas", style=Typography.SUBTITLE),
                self.exams_column,
            ],
        )
        return scaffold("Provas", self.route, content, self.router)

    def _form(self) -> ft.Container:
        return ft.Container(
            padding=Spacing.LG,
            border_radius=Radius.LG,
            bgcolor=Colors.SURFACE,
            border=ft.border.all(1, Colors.BORDER),
            content=ft.Column(
                spacing=Spacing.MD,
                controls=[
                    self.assessment_type,
                    self.subject,
                    self.title,
                    self.exam_date,
                    self.difficulty,
                    self.weight,
                    self.content,
                    ft.ElevatedButton("Cadastrar avaliação", icon=ft.Icons.EVENT_ROUNDED, on_click=self._create_exam),
                ],
            ),
        )

    def _create_exam(self, _event) -> None:
        self.exam_service.create_exam(
            self.subject.value or "Matéria",
            self.title.value or "Prova",
            self.exam_date.value or "2026-06-01",
            self.difficulty.value or "média",
            self.content.value or "",
            self.assessment_type.value or "prova",
            int(self.weight.value or "3"),
        )
        self.feedback.value = "Avaliação cadastrada. O cronograma passará a priorizar essa matéria."
        self._refresh_exams()
        self.page.update()

    def _refresh_exams(self) -> None:
        exams = self.exam_service.get_upcoming_exams()
        self.exams_column.controls = [self._exam_card(exam) for exam in exams] or [
            ft.Container(
                padding=Spacing.LG,
                border_radius=Radius.LG,
                bgcolor=Colors.SURFACE,
                content=ft.Text("Nenhuma prova cadastrada ainda.", color=Colors.TEXT_MUTED),
            )
        ]

    def _exam_card(self, exam: dict) -> ft.Container:
        high_priority = exam["priority"] >= 0.75
        return ft.Container(
            padding=Spacing.LG,
            border_radius=Radius.LG,
            bgcolor="#2A234B" if high_priority else Colors.CARD,
            border=ft.border.all(1, Colors.LAVENDER if high_priority else Colors.BORDER),
            content=ft.Column(
                spacing=Spacing.SM,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Text(exam["subject"], weight=ft.FontWeight.W_800, color=Colors.TEXT_PRIMARY),
                            ft.Text(exam.get("priority_label", f"Prioridade {exam['priority']}"), color=Colors.LAVENDER),
                        ],
                    ),
                    ft.Text(exam["title"], size=16, weight=ft.FontWeight.W_700),
                    ft.Text(
                        f"{exam.get('assessment_type', 'prova')} • {exam['exam_date']} • dificuldade {exam['difficulty']} • peso {exam.get('weight', 3)}",
                        style=Typography.CAPTION,
                    ),
                    ft.Text(exam["content"], color=Colors.TEXT_MUTED, size=12),
                ],
            ),
        )

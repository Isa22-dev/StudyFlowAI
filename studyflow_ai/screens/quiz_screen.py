from __future__ import annotations

import flet as ft

from studyflow_ai.components import make_hover_lift, scaffold, xp_snackbar
from studyflow_ai.core.constants import Colors, Radius, Spacing, Typography
from studyflow_ai.screens.base import BaseScreen
from studyflow_ai.services.mission_service import MissionService
from studyflow_ai.services.goal_service import GoalService
from studyflow_ai.services.streak_service import StreakService
from studyflow_ai.services.quiz_engine import QuizEngine


class QuizScreen(BaseScreen):
    route = "/quiz"

    def __init__(self, page: ft.Page, router, db):
        super().__init__(page, router, db)
        self.engine = QuizEngine()
        self.mission_service = MissionService(db)
        self.subject = "Programação"
        self.index = 0
        self.score = 0
        self.selected = -1
        self.answered = False
        self.questions = []

    def build(self) -> ft.View:
        subjects = [row["subject"] for row in self.db.get_subject_stats()] or ["Programação", "Matemática", "Biologia"]
        self.subject_dropdown = ft.Dropdown(
            label="Matéria",
            value=self.subject if self.subject in subjects else subjects[0],
            options=[ft.dropdown.Option(subject) for subject in subjects],
            border_radius=14,
            on_select=self._change_subject,
        )
        self.subject = self.subject_dropdown.value
        self.feedback = ft.Text("", size=13, weight=ft.FontWeight.W_700)
        self.feedback_wrap = ft.Container(
            opacity=0,
            offset=ft.Offset(0, 0.08),
            animate_opacity=ft.Animation(220, ft.AnimationCurve.EASE_OUT),
            animate_offset=ft.Animation(260, ft.AnimationCurve.EASE_OUT_CUBIC),
            content=self.feedback,
        )
        self.question_area = ft.Column(spacing=Spacing.MD)
        self.options_area = ft.Column(spacing=Spacing.SM)
        self.next_button = ft.OutlinedButton("Próxima", disabled=True, on_click=self._next_question)
        self._load_quiz()
        self._refresh_question()

        content = ft.ListView(
            expand=True,
            spacing=16,
            padding=20,
            auto_scroll=False,
            controls=[
                self._header(),
                self.subject_dropdown,
                self.question_area,
                self.options_area,
                self.feedback_wrap,
                self.next_button,
            ],
        )
        return scaffold("Quiz Gamificado", self.route, content, self.router)

    def _header(self) -> ft.Container:
        return ft.Container(
            padding=Spacing.LG,
            border_radius=Radius.LG,
            gradient=ft.LinearGradient(colors=["#19264A", "#121A30"]),
            border=ft.border.all(1, Colors.BORDER),
            content=ft.Row(
                spacing=Spacing.MD,
                controls=[
                    ft.Text("🐨", size=40),
                    ft.Column(
                        expand=True,
                        controls=[
                            ft.Text("Study Quiz Arena", weight=ft.FontWeight.W_800, color=Colors.LAVENDER),
                            ft.Text("A dificuldade se adapta conforme seus acertos e erros.", style=Typography.CAPTION),
                        ],
                    ),
                ],
            ),
        )

    def _load_quiz(self) -> None:
        stats = {row["subject"]: row for row in self.db.get_subject_stats()}
        difficulty = stats.get(self.subject, {}).get("difficulty_level", 2)
        self.questions = self.engine.build_quiz(self.subject, difficulty)
        self.index = 0
        self.score = 0
        self.selected = -1
        self.answered = False

    def _refresh_question(self) -> None:
        question = self.questions[self.index]
        self.question_area.controls = [
            ft.Container(
                padding=Spacing.LG,
                border_radius=Radius.LG,
                bgcolor=Colors.SURFACE,
                border=ft.border.all(1, Colors.BORDER),
                opacity=1,
                animate_opacity=ft.Animation(220, ft.AnimationCurve.EASE_OUT),
                animate_offset=ft.Animation(260, ft.AnimationCurve.EASE_OUT_CUBIC),
                content=ft.Column(
                    spacing=Spacing.SM,
                    controls=[
                        ft.Text(f"Pergunta {self.index + 1}/{len(self.questions)}", color=Colors.LAVENDER),
                        ft.ProgressBar(value=(self.index + 1) / len(self.questions), color=Colors.NEON_BLUE, bgcolor=Colors.CARD),
                        ft.Text(question["question"], size=18, weight=ft.FontWeight.W_800),
                    ],
                ),
            )
        ]
        self.options_area.controls = [
            self._option_card(idx, option)
            for idx, option in enumerate(question["options"])
        ]

    def _option_card(self, idx: int, option: str) -> ft.Container:
        correct = idx == self.questions[self.index]["correct"]
        selected = idx == self.selected
        if not self.answered:
            color = "#1B2A4A" if selected else Colors.CARD
            border_color = Colors.NEON_BLUE if selected else Colors.BORDER
        else:
            color = "#2A1F4A" if correct else "#4A1F33" if selected else Colors.CARD
            border_color = Colors.SUCCESS if correct else Colors.DANGER if selected else Colors.BORDER
        card = ft.Container(
            padding=Spacing.MD,
            border_radius=Radius.MD,
            bgcolor=color,
            border=ft.border.all(1, border_color),
            ink=True,
            scale=1.02 if selected else 1,
            animate=ft.Animation(220, ft.AnimationCurve.EASE_OUT),
            animate_scale=ft.Animation(180, ft.AnimationCurve.EASE_OUT_BACK),
            on_click=lambda e, idx=idx: self._answer(idx),
            content=ft.Text(option, weight=ft.FontWeight.W_700),
        )
        return make_hover_lift(card)

    def _answer(self, idx: int) -> None:
        if self.answered:
            return
        self.selected = idx
        self.answered = True
        correct = idx == self.questions[self.index]["correct"]
        if correct:
            self.score += 1
            self.mission_service.update_mission_progress("Acertar 5 questões")
            GoalService(self.db).update_goal_progress("questions", 1)
            StreakService(self.db).mark_study_today()
        self.db.record_quiz_answer(self.subject, correct)
        self.feedback.value = "Correto! +35 XP" if correct else "Quase. A dificuldade será ajustada para reforçar a base."
        self.feedback.color = Colors.SUCCESS if correct else Colors.DANGER
        self.feedback_wrap.opacity = 1
        self.feedback_wrap.offset = ft.Offset(0, 0)
        if correct:
            self.page.snack_bar = xp_snackbar("XP ganho pela resposta correta")
            self.page.snack_bar.open = True
        self.next_button.disabled = False
        if self.index == len(self.questions) - 1:
            self.next_button.text = "Finalizar"
        self._refresh_question()
        self.page.update()

    def _next_question(self, _event) -> None:
        if self.index < len(self.questions) - 1:
            self.index += 1
            self.selected = -1
            self.answered = False
            self.feedback.value = ""
            self.feedback_wrap.opacity = 0
            self.feedback_wrap.offset = ft.Offset(0, 0.08)
            self.next_button.disabled = True
            self._refresh_question()
        else:
            self.feedback.value = f"Quiz concluído: {self.score}/{len(self.questions)} acertos."
            self.mission_service.update_mission_progress("Concluir 1 quiz")
            self.next_button.disabled = True
        self.page.update()

    def _change_subject(self, _event) -> None:
        self.subject = self.subject_dropdown.value
        self._load_quiz()
        self.feedback.value = ""
        self.next_button.text = "Próxima"
        self.next_button.disabled = True
        self._refresh_question()
        self.page.update()

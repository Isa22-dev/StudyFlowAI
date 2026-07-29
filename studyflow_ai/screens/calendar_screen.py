from __future__ import annotations

import flet as ft

from studyflow_ai.components import make_hover_lift, mascot_card, scaffold, xp_snackbar
from studyflow_ai.core.constants import Colors, Radius, Spacing, Typography
from studyflow_ai.screens.base import BaseScreen
from studyflow_ai.services.mission_service import MissionService
from studyflow_ai.services.schedule_service import ScheduleService
from studyflow_ai.services.streak_service import StreakService
from studyflow_ai.services.goal_service import GoalService


class CalendarScreen(BaseScreen):
    route = "/calendar"

    def __init__(self, page: ft.Page, router, db):
        super().__init__(page, router, db)
        self.schedule_service = ScheduleService(db)
        self.mission_service = MissionService(db)
        self.tasks_column = ft.Column(spacing=Spacing.MD)
        self.feedback = ft.Text("", style=Typography.CAPTION)

    def build(self) -> ft.View:
        self.subjects = ft.TextField(label="Matérias", value="Matemática, Programação, Biologia", border_radius=14)
        self.days = ft.TextField(label="Dias disponíveis", value="Segunda, Quarta, Sexta", border_radius=14)
        self.hours = ft.TextField(label="Horários livres", value="19:00, 20:00", border_radius=14)
        self.difficulty = ft.TextField(label="Dificuldade percebida", value="Matemática alta, Programação média", border_radius=14)
        self.exams = ft.TextField(label="Provas (Matéria:AAAA-MM-DD)", value="Matemática:2026-06-05", border_radius=14)
        self.block_minutes = ft.Dropdown(
            label="Blocos",
            value="25",
            options=[ft.dropdown.Option("25"), ft.dropdown.Option("50")],
            border_radius=14,
        )
        self._refresh_tasks()

        content = ft.ListView(
            expand=True,
            spacing=16,
            padding=20,
            auto_scroll=False,
            controls=[
                mascot_card("Eu organizo sua semana priorizando provas próximas e matérias com menor desempenho."),
                self._routine_form(),
                self.feedback,
                ft.Text("Cronograma semanal", style=Typography.SUBTITLE),
                self.tasks_column,
            ],
        )
        return scaffold("Cronograma", self.route, content, self.router)

    def _routine_form(self) -> ft.Container:
        return ft.Container(
            padding=Spacing.LG,
            border_radius=Radius.LG,
            bgcolor=Colors.SURFACE,
            border=ft.border.all(1, Colors.BORDER),
            content=ft.Column(
                spacing=Spacing.MD,
                controls=[
                    ft.Text("Rotina inteligente", style=Typography.SUBTITLE),
                    self.subjects,
                    self.days,
                    self.hours,
                    self.difficulty,
                    self.exams,
                    self.block_minutes,
                    ft.ElevatedButton(
                        "Gerar plano semanal",
                        icon=ft.Icons.AUTO_AWESOME_ROUNDED,
                        on_click=self._generate_schedule,
                        bgcolor=Colors.NEON_BLUE,
                        color="#07101F",
                    ),
                ],
            ),
        )

    def _generate_schedule(self, _event) -> None:
        data = {
            "subjects": self.subjects.value or "",
            "days": self.days.value or "",
            "free_hours": self.hours.value or "",
            "difficulty": self.difficulty.value or "",
            "exam_dates": self.exams.value or "",
            "block_minutes": int(self.block_minutes.value or "25"),
        }
        self.db.save_study_inputs(data)
        self.schedule_service.generate_weekly_schedule(data)
        self.feedback.value = "Plano semanal gerado pelo agente Study."
        self._refresh_tasks()
        self.page.update()

    def _refresh_tasks(self) -> None:
        tasks = self.db.get_schedule_tasks()
        self.tasks_column.controls = [self._task_card(task) for task in tasks] or [
            ft.Container(
                padding=Spacing.LG,
                border_radius=Radius.LG,
                bgcolor=Colors.SURFACE,
                content=ft.Text("Cadastre sua rotina e gere o primeiro cronograma.", color=Colors.TEXT_MUTED),
            )
        ]

    def _task_card(self, task: dict) -> ft.Container:
        completed = bool(task["completed"])
        card = ft.Container(
            padding=Spacing.LG,
            border_radius=Radius.LG,
            bgcolor="#2A1F4A" if completed else Colors.CARD,
            border=ft.border.all(1, Colors.SUCCESS if completed else Colors.BORDER),
            animate=ft.Animation(260, ft.AnimationCurve.EASE_OUT),
            animate_scale=ft.Animation(180, ft.AnimationCurve.EASE_OUT),
            content=ft.Column(
                spacing=Spacing.SM,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Text(f"{task['day']} • {task['time']}", color=Colors.LAVENDER, weight=ft.FontWeight.W_700),
                            ft.Text(task["task_type"].upper(), size=10, color=Colors.TEXT_MUTED),
                        ],
                    ),
                    ft.Text(task["subject"], size=18, weight=ft.FontWeight.W_800),
                    ft.Text(task["task"], style=Typography.CAPTION),
                    ft.ElevatedButton(
                        "Concluída" if completed else f"Concluir +{task['xp_reward']} XP",
                        icon=ft.Icons.CHECK_CIRCLE_ROUNDED,
                        disabled=completed,
                        on_click=lambda e, task_id=task["id"]: self._complete_task(task_id),
                    ),
                ],
            ),
        )
        return make_hover_lift(card)

    def _complete_task(self, task_id: int) -> None:
        earned = self.schedule_service.mark_task_completed(task_id)
        if earned:
            self.mission_service.update_mission_progress("Concluir 2 tarefas")
            self.mission_service.update_mission_progress("Estudar 30 minutos")
            GoalService(self.db).update_goal_progress("daily_time", 25)
            GoalService(self.db).update_goal_progress("weekly_hours", 25)
            StreakService(self.db).mark_study_today()
            self.page.snack_bar = xp_snackbar(f"+{earned} XP por concluir tarefa")
            self.page.snack_bar.open = True
        self.feedback.value = f"Tarefa concluída. +{earned} XP." if earned else "Essa tarefa já foi concluída."
        self._refresh_tasks()
        self.page.update()

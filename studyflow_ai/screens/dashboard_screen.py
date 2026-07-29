from __future__ import annotations

import asyncio

import flet as ft

from studyflow_ai.components import FocusTimerModal, make_hover_lift, neon_card, scaffold, study_bubble, xp_snackbar
from studyflow_ai.core.constants import Colors, Radius, Spacing, Typography
from studyflow_ai.screens.base import BaseScreen
from studyflow_ai.services.exam_service import ExamService
from studyflow_ai.services.agent_service import AgentService
from studyflow_ai.services.agent_orchestrator import AgentOrchestrator
from studyflow_ai.services.mission_service import MissionService
from studyflow_ai.services.motivation_service import MotivationService
from studyflow_ai.services.notification_service import NotificationService
from studyflow_ai.services.revision_service import RevisionService
from studyflow_ai.services.study_companion import StudyCompanionService


class DashboardScreen(BaseScreen):
    route = "/dashboard"

    def build(self) -> ft.View:
        progress = self.db.get_progress()
        metrics = self.db.get_metrics()
        stats = self.db.get_subject_stats()
        self.mission_service = MissionService(self.db)
        agent_cycle = AgentOrchestrator(self.db).run_cycle()
        notification_service = NotificationService(self.db)
        notification_service.generate_notifications()
        notification_count = notification_service.unread_count()
        companion = StudyCompanionService()
        missions = self.mission_service.generate_daily_missions()
        pending_revisions = len(RevisionService(self.db).get_pending_revisions())
        upcoming_exams = len([exam for exam in ExamService(self.db).get_upcoming_exams() if exam["priority"] >= 0.5])
        xp_ratio = 0 if progress.xp_next == 0 else min(progress.xp / progress.xp_next, 1.0)
        bar_track_width = 320
        xp_fill = ft.Container(
            width=0,
            height=12,
            border_radius=50,
            animate=ft.Animation(900, ft.AnimationCurve.EASE_OUT_CUBIC),
            gradient=ft.LinearGradient(colors=[Colors.NEON_BLUE, Colors.NEON_PURPLE]),
        )
        self._xp_fill = xp_fill
        self._xp_target_width = bar_track_width * xp_ratio

        content = ft.ListView(
            expand=True,
            spacing=16,
            padding=20,
            auto_scroll=False,
            controls=[
                self._hero(progress),
                self._notification_entry(notification_count),
                *self._agent_cycle_feedback(agent_cycle),
                study_bubble(companion.dashboard_message(progress, metrics, pending_revisions, upcoming_exams)),
                self._xp_card(progress, xp_fill, bar_track_width),
                ft.ResponsiveRow(
                    controls=[
                        ft.Container(col={"xs": 6}, content=neon_card("Streak", f"{progress.streak} dias", "Consistência ativa")),
                        ft.Container(col={"xs": 6}, content=neon_card("Taxa de acerto", f"{int(metrics['accuracy'] * 100)}%", "Quiz adaptativo")),
                    ],
                ),
                ft.ResponsiveRow(
                    controls=[
                        ft.Container(col={"xs": 6}, content=neon_card("Tarefas", f"{metrics['tasks_completed']}/{metrics['total_tasks']}", "Cronograma")),
                        ft.Container(col={"xs": 6}, content=neon_card("Matérias", str(metrics["subjects_studied"]), "Estudadas")),
                    ],
                ),
                ft.Text("Progresso por matéria", style=Typography.SUBTITLE),
                *self._subject_progress_cards(stats),
                ft.Text("Missões diárias", style=Typography.SUBTITLE),
                ft.Row(
                    wrap=True,
                    spacing=Spacing.SM,
                    controls=[
                        ft.OutlinedButton("Estudar agora", icon=ft.Icons.PLAY_CIRCLE_ROUNDED, on_click=self._study_now),
                        ft.OutlinedButton("Modo Foco", icon=ft.Icons.TIMER_ROUNDED, on_click=self._open_focus_modal),
                        ft.OutlinedButton("Estou sem motivação", icon=ft.Icons.FAVORITE_ROUNDED, on_click=self._low_motivation),
                        ft.OutlinedButton("Exportar relatório", icon=ft.Icons.IOS_SHARE_ROUNDED, on_click=lambda e: self.router.go("/export")),
                        ft.OutlinedButton("Responsável", icon=ft.Icons.SUPERVISOR_ACCOUNT_ROUNDED, on_click=lambda e: self.router.go("/guardian")),
                    ],
                ),
                *[self._mission_card(mission) for mission in missions],
            ],
        )
        return scaffold("Dashboard", self.route, content, self.router)

    def on_mount(self) -> None:
        self.page.run_task(self._animate_xp, self._xp_fill, self._xp_target_width)

    def _hero(self, progress) -> ft.Container:
        return ft.Container(
            padding=Spacing.LG,
            border_radius=Radius.LG,
            gradient=ft.LinearGradient(colors=["#182445", "#121A31"]),
            border=ft.border.all(1, Colors.BORDER),
            content=ft.Column(
                spacing=Spacing.SM,
                controls=[
                    ft.Text(f"Olá, {progress.username}", size=22, weight=ft.FontWeight.W_800),
                    ft.Text("Seu agente de estudos já está pronto para priorizar o que mais importa.", color=Colors.TEXT_MUTED),
                ],
            ),
        )

    def _xp_card(self, progress, xp_fill: ft.Container, width: int) -> ft.Container:
        return ft.Container(
            padding=Spacing.LG,
            border_radius=Radius.LG,
            bgcolor=Colors.SURFACE,
            border=ft.border.all(1, Colors.BORDER),
            content=ft.Column(
                spacing=Spacing.SM,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Text(f"Nível {progress.level}", size=18, weight=ft.FontWeight.W_700),
                            ft.Text(f"{progress.xp}/{progress.xp_next} XP", color=Colors.LAVENDER),
                        ],
                    ),
                    ft.Container(width=width, height=12, border_radius=50, bgcolor=Colors.CARD_ELEVATED, content=xp_fill),
                ],
            ),
        )

    def _notification_entry(self, count: int) -> ft.Container:
        return ft.Container(
            padding=Spacing.LG,
            border_radius=Radius.LG,
            bgcolor="#202C4E" if count else Colors.SURFACE,
            border=ft.border.all(1, Colors.LAVENDER if count else Colors.BORDER),
            ink=True,
            on_click=lambda e: self.router.go("/notifications"),
            content=ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    ft.Row(
                        spacing=Spacing.SM,
                        controls=[
                            ft.Icon(ft.Icons.NOTIFICATIONS_ROUNDED, color=Colors.LAVENDER),
                            ft.Text("Central de alertas", weight=ft.FontWeight.W_800),
                        ],
                    ),
                    ft.Container(
                        padding=ft.Padding(10, 4, 10, 4),
                        border_radius=Radius.PILL,
                        bgcolor=Colors.NEON_PURPLE,
                        content=ft.Text(str(count), size=12, weight=ft.FontWeight.W_800),
                    ),
                ],
            ),
        )

    def _agent_cycle_feedback(self, agent_cycle: dict) -> list[ft.Control]:
        message = agent_cycle.get("confirmation_message")
        if not message:
            return []
        return [
            ft.Container(
                padding=Spacing.LG,
                border_radius=Radius.LG,
                bgcolor="#211A3D",
                border=ft.border.all(1, Colors.LAVENDER),
                content=ft.Row(
                    spacing=Spacing.SM,
                    controls=[
                        ft.Icon(ft.Icons.AUTO_AWESOME_ROUNDED, color=Colors.LAVENDER),
                        ft.Text(message, color=Colors.TEXT_PRIMARY, expand=True),
                    ],
                ),
            )
        ]

    def _subject_progress_cards(self, stats: list[dict]) -> list[ft.Control]:
        if not stats:
            return [
                ft.Container(
                    padding=Spacing.LG,
                    border_radius=Radius.LG,
                    bgcolor=Colors.SURFACE,
                    content=ft.Text("Gere um cronograma ou responda quizzes para iniciar o acompanhamento.", color=Colors.TEXT_MUTED),
                )
            ]
        return [self._subject_card(row) for row in stats]

    def _subject_card(self, row: dict) -> ft.Container:
        accuracy = 0 if row["total_answers"] == 0 else row["correct_answers"] / row["total_answers"]
        progress_value = min((row["studied_minutes"] / 300) * 0.55 + accuracy * 0.45, 1)
        card = ft.Container(
            padding=Spacing.LG,
            border_radius=Radius.LG,
            bgcolor=Colors.CARD,
            border=ft.border.all(1, Colors.BORDER),
            animate=ft.Animation(240, ft.AnimationCurve.EASE_OUT),
            animate_scale=ft.Animation(180, ft.AnimationCurve.EASE_OUT),
            content=ft.Column(
                spacing=Spacing.SM,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Text(row["subject"], weight=ft.FontWeight.W_800),
                            ft.Text(f"{int(progress_value * 100)}%", color=Colors.LAVENDER),
                        ],
                    ),
                    ft.Text(
                        f"{row['studied_minutes']} min • {row['correct_answers']}/{row['total_answers']} acertos",
                        style=Typography.CAPTION,
                    ),
                    ft.ProgressBar(value=progress_value, color=Colors.NEON_BLUE, bgcolor=Colors.CARD_ELEVATED, bar_height=9),
                ],
            ),
        )
        return make_hover_lift(card)

    def _mission_card(self, mission: dict) -> ft.Container:
        progress_value = 0 if mission["target"] == 0 else min(mission["progress"] / mission["target"], 1)
        completed = bool(mission["completed"])
        card = ft.Container(
            padding=Spacing.LG,
            border_radius=Radius.LG,
            bgcolor="#2A1F4A" if completed else Colors.CARD,
            border=ft.border.all(1, Colors.SUCCESS if completed else Colors.BORDER),
            animate=ft.Animation(240, ft.AnimationCurve.EASE_OUT),
            animate_scale=ft.Animation(180, ft.AnimationCurve.EASE_OUT),
            content=ft.Column(
                spacing=Spacing.SM,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Text(mission["title"], weight=ft.FontWeight.W_800),
                            ft.Text(f"+{mission['reward_xp']} XP", color=Colors.LAVENDER),
                        ],
                    ),
                    ft.Text(mission["description"], style=Typography.CAPTION),
                    ft.ProgressBar(value=progress_value, color=Colors.NEON_BLUE, bgcolor=Colors.CARD_ELEVATED, bar_height=8),
                    ft.ElevatedButton(
                        "Resgatar" if not completed else "Concluída",
                        disabled=completed or mission["progress"] < mission["target"],
                        on_click=lambda e, mission_id=mission["id"]: self._complete_mission(mission_id),
                    ),
                ],
            ),
        )
        return make_hover_lift(card)

    def _complete_mission(self, mission_id: int) -> None:
        earned = self.mission_service.complete_mission(mission_id)
        if earned:
            self.page.snack_bar = xp_snackbar(f"+{earned} XP por missão diária")
            self.page.snack_bar.open = True
            self.page.update()
        self.router.go(self.route)

    def _study_now(self, _event) -> None:
        result = AgentService(self.db, self.router.profile_state).process("Estudar agora")
        self.page.snack_bar = xp_snackbar(result.response[:140])
        self.page.snack_bar.open = True
        self.page.update()
        task = (result.updated_data or {}).get("task", {})
        FocusTimerModal(self.page, self.db, subject=task.get("subject")).open()

    def _open_focus_modal(self, _event) -> None:
        FocusTimerModal(self.page, self.db).open()

    def _low_motivation(self, _event) -> None:
        mission = MotivationService(self.db).create_micro_mission()
        self.page.snack_bar = xp_snackbar(f"{mission['title']} criada: +{mission['reward_xp']} XP")
        self.page.snack_bar.open = True
        self.page.update()
        self.router.go("/focus")

    async def _animate_xp(self, fill_bar: ft.Container, target_width: float):
        await asyncio.sleep(0.2)
        fill_bar.width = target_width
        try:
            fill_bar.update()
        except RuntimeError as exc:
            if "Control must be added to the page first" not in str(exc):
                raise

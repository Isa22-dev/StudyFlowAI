from __future__ import annotations

import flet as ft

from studyflow_ai.components import make_hover_lift, scaffold, study_bubble
from studyflow_ai.core.constants import Colors, Radius, Spacing, Typography
from studyflow_ai.screens.base import BaseScreen
from studyflow_ai.services.agent_orchestrator import AgentOrchestrator
from studyflow_ai.services.notification_service import NotificationService


class NotificationsScreen(BaseScreen):
    route = "/notifications"

    def __init__(self, page: ft.Page, router, db):
        super().__init__(page, router, db)
        self.notification_service = NotificationService(db)
        self.agent_orchestrator = AgentOrchestrator(db)
        self.notifications_column = ft.Column(spacing=Spacing.MD)
        self.confirmations_column = ft.Column(spacing=Spacing.MD)

    def build(self) -> ft.View:
        self._refresh_notifications()
        notifications = self.notification_service.get_notifications()
        content = ft.ListView(
            expand=True,
            spacing=16,
            padding=20,
            auto_scroll=False,
            controls=[
                study_bubble("Vou te avisar quando uma avaliação, revisão ou missão pedir atenção."),
                self.confirmations_column,
                self._priority_summary(notifications),
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Text("Central de notificações", style=Typography.SUBTITLE),
                        ft.OutlinedButton("Marcar lidas", icon=ft.Icons.DONE_ALL_ROUNDED, on_click=self._mark_read),
                    ],
                ),
                self.notifications_column,
            ],
        )
        return scaffold("Notificações", self.route, content, self.router)

    def _priority_summary(self, notifications: list[dict]) -> ft.ResponsiveRow:
        critical = len([item for item in notifications if "crítica" in item["priority"].lower()])
        high = len([item for item in notifications if "alta" in item["priority"].lower()])
        medium = len([item for item in notifications if "média" in item["priority"].lower()])
        return ft.ResponsiveRow(
            controls=[
                ft.Container(col={"xs": 4}, content=self._priority_card("Críticas", critical, "#4A1426")),
                ft.Container(col={"xs": 4}, content=self._priority_card("Altas", high, "#3A2038")),
                ft.Container(col={"xs": 4}, content=self._priority_card("Médias", medium, "#1B2A4A")),
            ]
        )

    def _priority_card(self, label: str, count: int, color: str) -> ft.Container:
        return ft.Container(
            padding=Spacing.MD,
            border_radius=Radius.LG,
            bgcolor=color,
            border=ft.border.all(1, Colors.BORDER),
            content=ft.Column(
                spacing=Spacing.XS,
                controls=[
                    ft.Text(str(count), size=22, weight=ft.FontWeight.W_800, color=Colors.LAVENDER),
                    ft.Text(label, size=11, color=Colors.TEXT_MUTED),
                ],
            ),
        )

    def _refresh_notifications(self) -> None:
        notifications = self.notification_service.generate_notifications()
        pending = self.agent_orchestrator.pending_confirmations()
        self.confirmations_column.controls = [self._confirmation_card(item) for item in pending]
        self.notifications_column.controls = [self._notification_card(item) for item in notifications] or [
            ft.Container(
                padding=Spacing.LG,
                border_radius=Radius.LG,
                bgcolor=Colors.SURFACE,
                content=ft.Text("Nenhum alerta por enquanto.", color=Colors.TEXT_MUTED),
            )
        ]

    def _notification_card(self, item: dict) -> ft.Container:
        unread = not bool(item["read"])
        card = ft.Container(
            padding=Spacing.LG,
            border_radius=Radius.LG,
            bgcolor="#202C4E" if unread else Colors.CARD,
            border=ft.border.all(1, Colors.LAVENDER if unread else Colors.BORDER),
            animate=ft.Animation(240, ft.AnimationCurve.EASE_OUT),
            animate_scale=ft.Animation(180, ft.AnimationCurve.EASE_OUT),
            ink=True,
            on_click=lambda e, route=item["route"]: self.router.go(route),
            content=ft.Column(
                spacing=Spacing.SM,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Text(item["title"], weight=ft.FontWeight.W_800),
                            ft.Text(item["priority"], size=11, color=Colors.LAVENDER),
                        ],
                    ),
                    ft.Text(item["message"], style=Typography.CAPTION),
                    ft.Text(item["category"].upper(), size=10, color=Colors.TEXT_MUTED),
                ],
            ),
        )
        return make_hover_lift(card)

    def _confirmation_card(self, item: dict) -> ft.Container:
        return ft.Container(
            padding=Spacing.LG,
            border_radius=Radius.LG,
            bgcolor="#2A1F4A",
            border=ft.border.all(1, Colors.LAVENDER),
            content=ft.Column(
                spacing=Spacing.SM,
                controls=[
                    ft.Row(
                        spacing=Spacing.SM,
                        controls=[
                            ft.Icon(ft.Icons.VERIFIED_USER_ROUNDED, color=Colors.LAVENDER),
                            ft.Text("Confirmação pendente", weight=ft.FontWeight.W_800),
                        ],
                    ),
                    ft.Text(item["summary"], color=Colors.TEXT_PRIMARY),
                    ft.Text(item["reason"], style=Typography.CAPTION),
                    ft.Row(
                        wrap=True,
                        spacing=Spacing.SM,
                        controls=[
                            ft.ElevatedButton(
                                "Aprovar",
                                icon=ft.Icons.CHECK_ROUNDED,
                                on_click=lambda e, confirmation_id=item["id"]: self._approve_confirmation(confirmation_id),
                            ),
                            ft.OutlinedButton(
                                "Recusar",
                                icon=ft.Icons.CLOSE_ROUNDED,
                                on_click=lambda e, confirmation_id=item["id"]: self._dismiss_confirmation(confirmation_id),
                            ),
                        ],
                    ),
                ],
            ),
        )

    def _approve_confirmation(self, confirmation_id: int) -> None:
        result = self.agent_orchestrator.approve_confirmation(confirmation_id)
        self.page.snack_bar = ft.SnackBar(ft.Text(result.get("message", "Ação aprovada.")))
        self.page.snack_bar.open = True
        self._refresh_notifications()
        self.page.update()

    def _dismiss_confirmation(self, confirmation_id: int) -> None:
        self.agent_orchestrator.dismiss_confirmation(confirmation_id)
        self.page.snack_bar = ft.SnackBar(ft.Text("Ação recusada. Study registrou sua decisão."))
        self.page.snack_bar.open = True
        self._refresh_notifications()
        self.page.update()

    def _mark_read(self, _event) -> None:
        self.notification_service.mark_all_read()
        self._refresh_notifications()
        self.page.update()

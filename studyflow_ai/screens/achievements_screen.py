from __future__ import annotations

import flet as ft

from studyflow_ai.components import make_hover_lift, scaffold, study_bubble
from studyflow_ai.core.constants import Colors, Radius, Spacing, Typography
from studyflow_ai.screens.base import BaseScreen


class AchievementsScreen(BaseScreen):
    route = "/achievements"

    def build(self) -> ft.View:
        achievements = self.db.get_achievements()
        content = ft.ListView(
            expand=True,
            spacing=16,
            padding=20,
            auto_scroll=False,
            controls=[
                study_bubble("Conquistas transformam esforço invisível em vitórias visíveis."),
                *[self._achievement_card(item) for item in achievements],
            ],
        )
        return scaffold("Conquistas", self.route, content, self.router)

    def _achievement_card(self, item: dict) -> ft.Container:
        unlocked = bool(item["unlocked"])
        card = ft.Container(
            padding=Spacing.LG,
            border_radius=Radius.LG,
            bgcolor="#202C4E" if unlocked else Colors.CARD,
            border=ft.border.all(1, Colors.LAVENDER if unlocked else Colors.BORDER),
            opacity=1 if unlocked else 0.62,
            animate_opacity=ft.Animation(240, ft.AnimationCurve.EASE_OUT),
            animate_scale=ft.Animation(180, ft.AnimationCurve.EASE_OUT),
            content=ft.Row(
                spacing=Spacing.MD,
                controls=[
                    ft.Text(item["icon"], size=34),
                    ft.Column(
                        expand=True,
                        spacing=Spacing.XS,
                        controls=[
                            ft.Text(item["title"], weight=ft.FontWeight.W_800),
                            ft.Text(item["description"], style=Typography.CAPTION),
                        ],
                    ),
                    ft.Icon(ft.Icons.LOCK_OPEN_ROUNDED if unlocked else ft.Icons.LOCK_ROUNDED, color=Colors.LAVENDER if unlocked else Colors.TEXT_MUTED),
                ],
            ),
        )
        return make_hover_lift(card)

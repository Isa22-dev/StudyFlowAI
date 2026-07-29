from __future__ import annotations

import flet as ft

from studyflow_ai.components.animations import make_hover_lift
from studyflow_ai.core.constants import Colors, Radius, Shadows, Spacing, Typography


def study_bubble(message: str, mood: str = "🐨") -> ft.Container:
    card = ft.Container(
        padding=Spacing.LG,
        border_radius=Radius.LG,
        gradient=ft.LinearGradient(colors=["#1B2542", "#11182D"]),
        border=ft.border.all(1, Colors.BORDER),
        shadow=Shadows.NEON_PURPLE,
        animate=ft.Animation(260, ft.AnimationCurve.EASE_OUT),
        animate_scale=ft.Animation(180, ft.AnimationCurve.EASE_OUT),
        content=ft.Row(
            spacing=Spacing.MD,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Container(
                    width=54,
                    height=54,
                    border_radius=27,
                    alignment=ft.alignment.center,
                    gradient=ft.LinearGradient(colors=[Colors.NEON_BLUE, Colors.NEON_PURPLE]),
                    content=ft.Text(mood, size=28),
                ),
                ft.Column(
                    expand=True,
                    spacing=Spacing.XS,
                    controls=[
                        ft.Text("Study", style=Typography.LABEL),
                        ft.Text(message, style=Typography.CAPTION),
                        typing_dots(),
                    ],
                ),
            ],
        ),
    )
    return make_hover_lift(card)


def typing_dots() -> ft.Row:
    return ft.Row(
        tight=True,
        spacing=4,
        controls=[
            ft.Container(width=5, height=5, border_radius=3, bgcolor=Colors.LAVENDER),
            ft.Container(width=5, height=5, border_radius=3, bgcolor=Colors.NEON_BLUE),
            ft.Container(width=5, height=5, border_radius=3, bgcolor=Colors.NEON_PURPLE),
        ],
    )

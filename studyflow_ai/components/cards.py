from __future__ import annotations

import flet as ft

from studyflow_ai.components.animations import make_hover_lift
from studyflow_ai.components.brand import study_avatar
from studyflow_ai.components.effects import gradient
from studyflow_ai.core.constants import Colors, Radius, Shadows, Spacing, Typography


def premium_card(
    content: ft.Control,
    padding: int = Spacing.LG,
    elevated: bool = True,
    ink: bool = False,
    on_click=None,
) -> ft.Container:
    card = ft.Container(
        animate=ft.Animation(250, ft.AnimationCurve.EASE_OUT),
        animate_opacity=ft.Animation(300, ft.AnimationCurve.EASE_OUT),
        animate_scale=ft.Animation(180, ft.AnimationCurve.EASE_OUT),
        padding=padding,
        border_radius=Radius.LG,
        ink=ink,
        on_click=on_click,
        gradient=gradient(Colors.GRADIENT_CARD),
        border=ft.border.all(1, Colors.BORDER),
        shadow=Shadows.ELEVATED if elevated else Shadows.CARD,
        content=content,
    )
    return make_hover_lift(card, selected_shadow=Shadows.NEON_BLUE, default_shadow=card.shadow)


def section_card(title: str, subtitle: str | None = None, content: ft.Control | None = None) -> ft.Container:
    controls: list[ft.Control] = [ft.Text(title, style=Typography.SUBTITLE)]

    if subtitle:
        controls.append(ft.Text(subtitle, style=Typography.CAPTION))
    if content:
        controls.append(content)

    return premium_card(ft.Column(spacing=Spacing.MD, controls=controls), elevated=False)


def mascot_card(message: str) -> ft.Container:
    return premium_card(
        ft.Row(
            spacing=Spacing.MD,
            controls=[
                study_avatar(),
                ft.Column(
                    expand=True,
                    spacing=Spacing.XS,
                    controls=[
                        ft.Text("Study (seu guia)", style=Typography.LABEL),
                        ft.Text(message, style=Typography.CAPTION),
                    ],
                ),
            ],
        ),
        elevated=True,
    )


def neon_card(title: str, value: str, subtitle: str) -> ft.Container:
    return premium_card(
        ft.Column(
            spacing=Spacing.SM,
            controls=[
                ft.Text(title, style=Typography.CAPTION),
                ft.Text(value, size=24, weight=ft.FontWeight.W_800, color=Colors.TEXT_PRIMARY),
                ft.Text(subtitle, size=11, color=Colors.LAVENDER),
            ],
        ),
        padding=Spacing.LG,
        elevated=False,
        ink=True,
    )


def NeonCard(title: str, value: str, subtitle: str) -> ft.Container:
    return neon_card(title, value, subtitle)


def ProgressCard(title: str, value: float, subtitle: str = "") -> ft.Container:
    return premium_card(
        ft.Column(
            spacing=Spacing.SM,
            controls=[
                ft.Text(title, style=Typography.SUBTITLE),
                ft.ProgressBar(value=value, color=Colors.NEON_BLUE, bgcolor=Colors.CARD_ELEVATED, bar_height=9),
                ft.Text(subtitle or f"{int(value * 100)}%", style=Typography.CAPTION),
            ],
        ),
        elevated=False,
    )


def StudyMessageCard(message: str) -> ft.Container:
    return mascot_card(message)


def EmptyStateCard(message: str) -> ft.Container:
    return premium_card(
        ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=Spacing.SM,
            controls=[
                ft.Text("🐨", size=36),
                ft.Text(message, text_align=ft.TextAlign.CENTER, color=Colors.TEXT_MUTED),
            ],
        ),
        elevated=False,
    )


def NotificationBadge(count: int) -> ft.Container:
    return ft.Container(
        padding=ft.Padding(9, 4, 9, 4),
        border_radius=Radius.PILL,
        bgcolor=Colors.NEON_PURPLE,
        content=ft.Text(str(count), size=11, weight=ft.FontWeight.W_800),
    )

from __future__ import annotations

import flet as ft

from studyflow_ai.core.constants import Colors, Radius


def xp_bar(current: int, total: int) -> ft.Column:
    value = 0 if total == 0 else current / total
    return ft.Column(
        spacing=8,
        controls=[
            ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    ft.Text("XP", color=Colors.TEXT_MUTED),
                    ft.Text(f"{current}/{total}", color=Colors.LAVENDER),
                ],
            ),
            ft.ProgressBar(
                value=value,
                height=10,
                color=Colors.LAVENDER_NEON,
                bgcolor=Colors.CARD_ELEVATED,
                bar_height=10,
                border_radius=Radius.PILL,
            ),
        ],
    )

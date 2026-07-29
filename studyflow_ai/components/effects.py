from __future__ import annotations

import flet as ft

from studyflow_ai.core.constants import Colors


def gradient(colors: list[str] | None = None) -> ft.LinearGradient:
    return ft.LinearGradient(
        begin=ft.alignment.top_left,
        end=ft.alignment.bottom_right,
        colors=colors or Colors.GRADIENT_PREMIUM,
    )

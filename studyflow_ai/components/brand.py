from __future__ import annotations

import flet as ft

from studyflow_ai.components.effects import gradient
from studyflow_ai.core.constants import Shadows


def study_avatar(size: int = 52, label: str = "S") -> ft.Container:
    return ft.Container(
        width=size,
        height=size,
        border_radius=size // 2,
        gradient=gradient(),
        shadow=Shadows.NEON_PURPLE,
        animate_scale=ft.Animation(260, ft.AnimationCurve.EASE_OUT_BACK),
        animate_opacity=ft.Animation(260, ft.AnimationCurve.EASE_OUT),
        scale=1,
        alignment=ft.alignment.center,
        content=ft.Text(label, size=size * 0.42, weight=ft.FontWeight.W_800, color="#FFFFFF"),
    )

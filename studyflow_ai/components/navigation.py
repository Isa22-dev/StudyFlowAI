from __future__ import annotations

import flet as ft

from studyflow_ai.components.effects import gradient
from studyflow_ai.core.constants import Colors, Radius, Shadows


def bottom_nav(active: str, router) -> ft.Container:
    items = [
        ("Dashboard", "/dashboard", ft.Icons.HOME_ROUNDED),
        ("Alertas", "/notifications", ft.Icons.NOTIFICATIONS_ROUNDED),
        ("Cronograma", "/calendar", ft.Icons.CALENDAR_MONTH_ROUNDED),
        ("Stats", "/stats", ft.Icons.INSIGHTS_ROUNDED),
        ("Quiz", "/quiz", ft.Icons.BOLT_ROUNDED),
        ("Revisão", "/review", ft.Icons.STYLE_ROUNDED),
        ("Foco", "/focus", ft.Icons.TIMER_ROUNDED),
        ("Metas", "/goals", ft.Icons.FLAG_ROUNDED),
        ("Chat", "/chat", ft.Icons.SMART_TOY_ROUNDED),
        ("Troféus", "/achievements", ft.Icons.EMOJI_EVENTS_ROUNDED),
        ("Perfil", "/profile", ft.Icons.PERSON_ROUNDED),
        ("Config", "/settings", ft.Icons.SETTINGS_ROUNDED),
    ]

    return ft.Container(
        padding=ft.padding.symmetric(horizontal=8, vertical=10),
        border_radius=Radius.XL,
        gradient=gradient(["#10182E", "#0C1326"]),
        border=ft.border.all(1, Colors.BORDER),
        shadow=Shadows.ELEVATED,
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_AROUND,
            controls=[
                ft.IconButton(
                    icon=icon,
                    icon_color=Colors.LAVENDER_NEON if route == active else Colors.TEXT_MUTED,
                    style=ft.ButtonStyle(
                        bgcolor={
                            ft.ControlState.DEFAULT: Colors.TRANSPARENT,
                            ft.ControlState.HOVERED: "#2A1F4A",
                        }
                    ),
                    tooltip=label,
                    on_click=lambda e, route=route: router.go(route),
                )
                for label, route, icon in items
            ],
        ),
    )

from __future__ import annotations

import flet as ft

from studyflow_ai.components.animations import entrance_container
from studyflow_ai.components.navigation import bottom_nav
from studyflow_ai.core.constants import Colors, Spacing, Typography


def scaffold(title: str, active_route: str, body: ft.Control, router) -> ft.View:
    main_content = entrance_container(ft.Container(expand=True, content=body), expand=True)
    return ft.View(
        route=active_route,
        bgcolor=Colors.BG,
        padding=Spacing.LG,
        controls=[
            ft.SafeArea(
                expand=True,
                content=ft.Column(
                    expand=True,
                    spacing=Spacing.LG,
                    controls=[
                        ft.Text(title, style=Typography.DISPLAY),
                        main_content,
                        bottom_nav(active_route, router),
                    ],
                ),
            )
        ],
    )

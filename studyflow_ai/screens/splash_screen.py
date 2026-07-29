from __future__ import annotations

import asyncio

import flet as ft

from studyflow_ai.components import neon_loading
from studyflow_ai.core.constants import Colors, Shadows
from studyflow_ai.screens.base import BaseScreen


class SplashScreen(BaseScreen):
    route = "/splash"

    def build(self) -> ft.View:
        self.logo = ft.Container(
            opacity=0,
            scale=0.86,
            animate_opacity=ft.Animation(520, ft.AnimationCurve.EASE_OUT),
            animate_scale=ft.Animation(620, ft.AnimationCurve.EASE_OUT_BACK),
            width=120,
            height=120,
            border_radius=60,
            alignment=ft.alignment.center,
            gradient=ft.LinearGradient(colors=[Colors.NEON_BLUE, Colors.NEON_PURPLE]),
            shadow=Shadows.NEON_PURPLE,
            content=ft.Text("🐨", size=72),
        )
        self.title = ft.Container(
            opacity=0,
            offset=ft.Offset(0, 0.12),
            animate_opacity=ft.Animation(500, ft.AnimationCurve.EASE_OUT),
            animate_offset=ft.Animation(500, ft.AnimationCurve.EASE_OUT_CUBIC),
            content=ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Text("StudyFlow AI", size=36, weight=ft.FontWeight.W_800),
                    ft.Text("Seu fluxo inteligente de estudos", color=Colors.TEXT_MUTED),
                ],
            ),
        )
        return ft.View(
            route=self.route,
            bgcolor=Colors.BG,
            controls=[
                ft.SafeArea(
                    expand=True,
                    content=ft.Container(
                        expand=True,
                        alignment=ft.alignment.center,
                        content=ft.Column(
                            alignment=ft.MainAxisAlignment.CENTER,
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                            spacing=18,
                            controls=[
                                self.logo,
                                self.title,
                                neon_loading(),
                            ],
                        ),
                    ),
                )
            ],
        )

    def on_mount(self) -> None:
        self.logo.opacity = 1
        self.logo.scale = 1
        self.title.opacity = 1
        self.title.offset = ft.Offset(0, 0)
        self.logo.update()
        self.title.update()
        self.page.run_task(self._go_next)

    async def _go_next(self):
        await asyncio.sleep(1.8)
        self.router.go("/dashboard" if self.db.is_onboarded() else "/onboarding")

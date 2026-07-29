from __future__ import annotations

import flet as ft

from studyflow_ai.core.constants import Colors
from studyflow_ai.screens.base import BaseScreen
from studyflow_ai.services.auth_service import AuthService


class LoginScreen(BaseScreen):
    route = "/login"

    def build(self) -> ft.View:
        email = ft.TextField(label="Email", border_radius=14, bgcolor="#121B33")
        password = ft.TextField(label="Senha", password=True, can_reveal_password=True, border_radius=14, bgcolor="#121B33")
        name = ft.TextField(label="Nome para cadastro", border_radius=14, bgcolor="#121B33")
        feedback = ft.Text("", color=Colors.TEXT_MUTED)
        auth = AuthService(self.db)
        auth.ensure_guest()

        def do_login(_):
            if auth.login(email.value or "bella@studyflow.local", password.value or "1234"):
                self.router.go("/dashboard" if self.db.is_onboarded() else "/onboarding")
            else:
                feedback.value = "Não consegui entrar. Confira e-mail e senha."
                self.page.update()

        def do_register(_):
            if auth.register(name.value or "Aluno", email.value or "", password.value or ""):
                feedback.value = "Cadastro criado. Agora entre com seus dados."
            else:
                feedback.value = "Preencha nome, e-mail e senha ou use outro e-mail."
            self.page.update()

        return ft.View(
            route=self.route,
            bgcolor=Colors.BG,
            padding=24,
            controls=[
                ft.SafeArea(
                    content=ft.Column(
                        alignment=ft.MainAxisAlignment.CENTER,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Text("🐨", size=74),
                            ft.Text("Welcome back", size=28, weight=ft.FontWeight.W_800),
                            ft.Text("Study te ajuda a manter foco e consistência.", color=Colors.TEXT_MUTED),
                            email,
                            password,
                            name,
                            ft.ElevatedButton(
                                "Entrar",
                                style=ft.ButtonStyle(
                                    shape=ft.RoundedRectangleBorder(radius=14),
                                    bgcolor=Colors.NEON_BLUE,
                                    color="#0B0F1A",
                                    elevation=8,
                                ),
                                on_click=do_login,
                                width=220,
                                height=48,
                            ),
                            ft.OutlinedButton("Criar cadastro", on_click=do_register),
                            feedback,
                        ],
                    )
                )
            ],
        )

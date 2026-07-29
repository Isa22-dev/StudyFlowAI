from __future__ import annotations

import flet as ft

from studyflow_ai.components import scaffold, study_bubble
from studyflow_ai.core.constants import Colors, Spacing, Typography
from studyflow_ai.screens.base import BaseScreen
from studyflow_ai.services.email_service import EmailService
from studyflow_ai.theme.colors import apply_theme


class SettingsScreen(BaseScreen):
    route = "/settings"

    def build(self) -> ft.View:
        settings = self._settings()
        self.name = ft.TextField(label="Nome", value=settings.get("display_name", "Bella"), border_radius=14)
        self.email = ft.TextField(label="E-mail", value=settings.get("email", ""), border_radius=14)
        self.avatar = ft.Dropdown(label="Avatar", value=settings.get("avatar", "study"), options=[ft.dropdown.Option(v) for v in ["study", "panda", "rabbit", "cat", "dog"]], border_radius=14)
        self.daily_goal = ft.TextField(label="Meta diária em minutos", value=str(settings.get("daily_goal_minutes", 30)), border_radius=14)
        self.notifications = ft.Switch(label="Notificações inteligentes", value=bool(settings.get("notifications_enabled", 1)))
        self.email_notifications = ft.Switch(label="Enviar notificações por e-mail", value=bool(settings.get("email_notifications_enabled", 0)))
        self.make_webhook_url = ft.TextField(
            label="Webhook do Make",
            value=settings.get("make_webhook_url", ""),
            hint_text="https://hook.us1.make.com/xxxxxx",
            border_radius=14,
        )
        self.autonomy_mode = ft.Dropdown(
            label="Modo de autonomia",
            value=settings.get("autonomy_mode", "assistido"),
            options=[
                ft.dropdown.Option("manual", "Manual"),
                ft.dropdown.Option("assistido", "Assistido"),
                ft.dropdown.Option("automatico", "Automático"),
            ],
            border_radius=14,
        )
        self.theme = ft.Dropdown(
            label="Tema",
            value=settings.get("theme", "dark_neon"),
            options=[ft.dropdown.Option("dark_neon"), ft.dropdown.Option("lavender_focus")],
            border_radius=14,
            on_select=self._apply_selected_theme,
        )
        self.feedback = ft.Text("", style=Typography.CAPTION)
        if self.router.flash_message:
            self.feedback.value = self.router.flash_message
            self.feedback.color = Colors.SUCCESS
            self.router.flash_message = ""
        content = ft.ListView(
            expand=True,
            spacing=16,
            padding=20,
            auto_scroll=False,
            controls=[
                study_bubble("Configurações salvam seu jeito de estudar sem complicar."),
                self.name,
                self.email,
                self.avatar,
                self.daily_goal,
                self.notifications,
                self.email_notifications,
                self.make_webhook_url,
                self.autonomy_mode,
                self.theme,
                ft.ElevatedButton("Salvar configurações", icon=ft.Icons.SAVE_ROUNDED, on_click=self._save),
                ft.OutlinedButton("Testar conexão", icon=ft.Icons.CLOUD_SYNC_ROUNDED, on_click=self._test_make_connection),
                ft.OutlinedButton("Redefinir progresso", icon=ft.Icons.RESTART_ALT_ROUNDED, on_click=self._reset),
                self.feedback,
            ],
        )
        return scaffold("Configurações", self.route, content, self.router)

    def _settings(self) -> dict:
        with self.db._connect() as conn:
            row = conn.execute("SELECT * FROM user_settings WHERE user_id = 1").fetchone()
        return dict(row) if row else {}

    def _save(self, _, update: bool = True):
        with self.db._connect() as conn:
            conn.execute(
                """
                INSERT INTO user_settings (user_id, display_name, email, avatar, daily_goal_minutes, notifications_enabled, email_notifications_enabled, autonomy_mode, make_webhook_url, theme)
                VALUES (1, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(user_id) DO UPDATE SET
                    display_name = excluded.display_name,
                    email = excluded.email,
                    avatar = excluded.avatar,
                    daily_goal_minutes = excluded.daily_goal_minutes,
                    notifications_enabled = excluded.notifications_enabled,
                    email_notifications_enabled = excluded.email_notifications_enabled,
                    autonomy_mode = excluded.autonomy_mode,
                    make_webhook_url = excluded.make_webhook_url,
                    theme = excluded.theme
                """,
                (
                    self.name.value,
                    self.email.value,
                    self.avatar.value,
                    int(self.daily_goal.value or "30"),
                    1 if self.notifications.value else 0,
                    1 if self.email_notifications.value else 0,
                    self.autonomy_mode.value,
                    self.make_webhook_url.value,
                    self.theme.value,
                ),
            )
            conn.execute("UPDATE user_progress SET username = ? WHERE id = 1", (self.name.value,))
            conn.commit()
        self.feedback.value = "Configurações salvas com sucesso."
        self.feedback.color = Colors.SUCCESS
        if update:
            self.page.update()

    def _apply_selected_theme(self, _event) -> None:
        selected_theme = self.theme.value or "dark_neon"
        with self.db._connect() as conn:
            conn.execute(
                """
                INSERT INTO user_settings (user_id, display_name, email, avatar, daily_goal_minutes, notifications_enabled, email_notifications_enabled, autonomy_mode, make_webhook_url, theme)
                VALUES (1, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(user_id) DO UPDATE SET theme = excluded.theme
                """,
                (
                    self.name.value,
                    self.email.value,
                    self.avatar.value,
                    int(self.daily_goal.value or "30"),
                    1 if self.notifications.value else 0,
                    1 if self.email_notifications.value else 0,
                    self.autonomy_mode.value,
                    self.make_webhook_url.value,
                    selected_theme,
                ),
            )
            conn.commit()
        apply_theme(self.page, selected_theme, update=False)
        self.router.flash_message = "Tema aplicado com sucesso"
        self.router.go(self.route)

    def _test_make_connection(self, _event) -> None:
        self._save(_event, update=False)
        result = EmailService(self.db).test_connection(self.email.value or "")
        self.feedback.value = result.message
        self.feedback.color = Colors.SUCCESS if result.ok else Colors.WARNING
        self.page.update()

    def _reset(self, _):
        dialog = ft.AlertDialog(
            modal=True,
            title=ft.Text("Redefinir progresso?"),
            content=ft.Text("Essa ação apaga XP, histórico de XP e tentativas de quiz. O Study só faz isso com sua confirmação."),
            actions=[
                ft.TextButton("Cancelar", on_click=self._close_reset_dialog),
                ft.ElevatedButton("Confirmar redefinição", icon=ft.Icons.RESTART_ALT_ROUNDED, on_click=self._confirm_reset),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self.page.dialog = dialog
        dialog.open = True
        self.page.update()

    def _close_reset_dialog(self, _event) -> None:
        if self.page.dialog:
            self.page.dialog.open = False
        self.page.update()

    def _confirm_reset(self, _event) -> None:
        with self.db._connect() as conn:
            conn.execute("UPDATE user_progress SET level = 1, xp = 0, xp_next = 1000, streak = 0 WHERE id = 1")
            conn.execute("DELETE FROM xp_history")
            conn.execute("DELETE FROM quiz_attempts")
            conn.execute(
                """
                INSERT INTO agent_action_history (action_type, status, summary, reason, payload, created_at)
                VALUES ('reset_progress', 'confirmed_executed', 'Study redefiniu seu progresso com confirmação.', 'Ação sensível aprovada nas configurações.', '{}', datetime('now'))
                """
            )
            conn.commit()
        if self.page.dialog:
            self.page.dialog.open = False
        self.feedback.value = "Progresso redefinido."
        self.feedback.color = Colors.WARNING
        self.page.update()

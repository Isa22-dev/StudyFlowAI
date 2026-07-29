from __future__ import annotations

import flet as ft

from studyflow_ai.components import FocusTimerModal, scaffold
from studyflow_ai.core.constants import Colors
from studyflow_ai.screens.base import BaseScreen
from studyflow_ai.services.ai_chat import AIChatService, ChatMessage


class ChatScreen(BaseScreen):
    route = "/chat"
    max_content_width = 760

    def __init__(self, page: ft.Page, router, db):
        super().__init__(page, router, db)
        self.ai_service = AIChatService(db, router.profile_state)
        self.response_mode = "simples"
        self.mode_label = ft.Text("Modo atual: simples", size=12, color=Colors.TEXT_MUTED)
        self.messages: list[ChatMessage] = [
            ChatMessage(
                role="assistant",
                content="Oi, eu sou o Study. Posso conversar, explicar conteúdos, criar materiais e organizar seu app de estudos.",
            )
        ]

    def build(self) -> ft.View:
        chat_list = ft.ListView(
            expand=True,
            spacing=14,
            auto_scroll=True,
            padding=ft.Padding(left=4, right=4, top=4, bottom=4),
        )
        message_input = ft.TextField(
            expand=True,
            multiline=True,
            min_lines=1,
            max_lines=4,
            border=ft.InputBorder.NONE,
            hint_text="Pergunte ao Study...",
            hint_style=ft.TextStyle(color=Colors.TEXT_MUTED),
            text_style=ft.TextStyle(color=Colors.TEXT_PRIMARY, size=14),
            on_submit=lambda e: self._send_message(message_input, chat_list),
        )

        def send_click(e):
            self._send_message(message_input, chat_list)

        for message in self.messages:
            chat_list.controls.append(self._message_bubble(message))

        content = ft.Column(
            expand=True,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=12,
            controls=[
                self._study_header(),
                ft.Container(
                    expand=True,
                    width=self.max_content_width,
                    padding=ft.Padding(left=2, right=2, top=0, bottom=0),
                    content=chat_list,
                ),
                self._mode_toggle(),
                self._quick_suggestions(message_input),
                self._composer(message_input, send_click),
            ],
        )

        return scaffold("Chat IA", self.route, content, self.router)

    def _study_header(self) -> ft.Container:
        return ft.Container(
            width=self.max_content_width,
            padding=16,
            border_radius=20,
            border=ft.border.all(1, "#2B3B62"),
            gradient=ft.LinearGradient(
                begin=ft.alignment.top_left,
                end=ft.alignment.bottom_right,
                colors=["#182445", "#121A31"],
            ),
            shadow=ft.BoxShadow(blur_radius=24, color="#303AA8FF", spread_radius=0.2),
            content=ft.Row(
                spacing=14,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    self._study_avatar(size=58),
                    ft.Column(
                        expand=True,
                        spacing=6,
                        controls=[
                            ft.Row(
                                spacing=8,
                                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[
                                    ft.Text("Study", size=18, weight=ft.FontWeight.W_800),
                                    ft.Container(
                                        padding=ft.Padding(left=8, right=8, top=3, bottom=3),
                                        border_radius=999,
                                        bgcolor="#1B2B4C",
                                        content=ft.Text("IA de estudos", size=10, color=Colors.LAVENDER),
                                    ),
                                ],
                            ),
                            ft.Text(
                                "Seu copiloto para revisar conteúdos, organizar rotina e praticar com perguntas.",
                                size=12,
                                color=Colors.TEXT_MUTED,
                            ),
                        ],
                    ),
                ],
            ),
        )

    def _study_avatar(self, size: int = 38) -> ft.Container:
        return ft.Container(
            width=size,
            height=size,
            border_radius=size // 2,
            gradient=ft.LinearGradient(colors=[Colors.NEON_BLUE, Colors.NEON_PURPLE]),
            shadow=ft.BoxShadow(blur_radius=18, color="#503AA8FF", spread_radius=0.2),
            alignment=ft.alignment.center,
            content=ft.Text("S", size=size * 0.42, weight=ft.FontWeight.W_800, color="#FFFFFF"),
        )

    def _message_bubble(self, message: ChatMessage) -> ft.Control:
        is_user = message.role == "user"
        bubble_color = "#1F6FEB" if is_user else Colors.CARD
        text_color = "#FFFFFF" if is_user else Colors.TEXT_PRIMARY

        bubble = ft.Container(
            width=self._message_max_width(),
            padding=ft.Padding(left=14, right=14, top=12, bottom=12),
            border_radius=ft.BorderRadius(
                top_left=20,
                top_right=20,
                bottom_left=20 if is_user else 6,
                bottom_right=6 if is_user else 20,
            ),
            bgcolor=bubble_color,
            border=None if is_user else ft.border.all(1, "#28375E"),
            shadow=ft.BoxShadow(blur_radius=12, color="#202A46AA", spread_radius=0.1),
            content=ft.Column(
                spacing=6,
                controls=[
                    ft.Text(
                        "Você" if is_user else "Study",
                        size=11,
                        color="#DDEBFF" if is_user else Colors.LAVENDER,
                        weight=ft.FontWeight.W_700,
                    ),
                    ft.Text(
                        message.content,
                        size=14,
                        color=text_color,
                        selectable=True,
                    ),
                ],
            ),
        )

        controls: list[ft.Control] = [bubble]
        if not is_user:
            controls.insert(0, self._study_avatar())

        return ft.Row(
            alignment=ft.MainAxisAlignment.END if is_user else ft.MainAxisAlignment.START,
            vertical_alignment=ft.CrossAxisAlignment.END,
            spacing=8,
            controls=controls,
        )

    def _mode_toggle(self) -> ft.Container:
        return ft.Container(
            width=self.max_content_width,
            content=ft.Row(
                spacing=8,
                controls=[
                    self._mode_button("Modo simples", "simples"),
                    self._mode_button("Modo técnico", "técnico"),
                    self.mode_label,
                ],
            ),
        )

    def _mode_button(self, label: str, mode: str) -> ft.Control:
        selected = self.response_mode == mode
        button_cls = ft.ElevatedButton if selected else ft.OutlinedButton
        return button_cls(
            label,
            icon=ft.Icons.SCHOOL_ROUNDED if mode == "técnico" else ft.Icons.LIGHTBULB_OUTLINE_ROUNDED,
            style=ft.ButtonStyle(
                color={ft.ControlState.DEFAULT: "#FFFFFF" if selected else Colors.LAVENDER},
                bgcolor={ft.ControlState.DEFAULT: Colors.NEON_PURPLE if selected else Colors.TRANSPARENT},
                side={ft.ControlState.DEFAULT: ft.BorderSide(1, "#33456F")},
                shape={ft.ControlState.DEFAULT: ft.RoundedRectangleBorder(radius=18)},
            ),
            on_click=lambda e, mode=mode: self._set_mode(mode),
        )

    def _quick_suggestions(self, message_input: ft.TextField) -> ft.Container:
        suggestions = [
            "Estudar agora",
            "Estou sem motivação",
            "Revisar para prova",
            "Gerar cronograma",
            "Criar quiz",
            "Me ensina",
            "Resolva comigo",
            "Explicar conteúdo",
            "Resumir",
            "Organizar semana",
            "Modo simples",
            "Modo técnico",
        ]

        return ft.Container(
            width=self.max_content_width,
            content=ft.Row(
                spacing=8,
                wrap=True,
                controls=[
                    ft.OutlinedButton(
                        suggestion,
                        icon=ft.Icons.AUTO_AWESOME_ROUNDED,
                        style=ft.ButtonStyle(
                            color={ft.ControlState.DEFAULT: Colors.LAVENDER},
                            side={ft.ControlState.DEFAULT: ft.BorderSide(1, "#33456F")},
                            shape={ft.ControlState.DEFAULT: ft.RoundedRectangleBorder(radius=18)},
                            bgcolor={ft.ControlState.HOVERED: "#1A2440"},
                        ),
                        on_click=lambda e, suggestion=suggestion: self._use_suggestion(message_input, suggestion),
                    )
                    for suggestion in suggestions
                ],
            )
        )

    def _composer(self, message_input: ft.TextField, send_click) -> ft.Container:
        return ft.Container(
            width=self.max_content_width,
            padding=ft.Padding(left=14, right=8, top=8, bottom=8),
            border_radius=22,
            bgcolor="#11182D",
            border=ft.border.all(1, "#2B3A63"),
            shadow=ft.BoxShadow(blur_radius=22, color="#233AA8AA", spread_radius=0.2),
            content=ft.Row(
                spacing=8,
                vertical_alignment=ft.CrossAxisAlignment.END,
                controls=[
                    ft.Icon(ft.Icons.CHAT_BUBBLE_OUTLINE_ROUNDED, color=Colors.TEXT_MUTED, size=20),
                    message_input,
                    ft.IconButton(
                        icon=ft.Icons.SEND_ROUNDED,
                        icon_color="#FFFFFF",
                        bgcolor=Colors.NEON_BLUE,
                        tooltip="Enviar",
                        on_click=send_click,
                    ),
                ],
            ),
        )

    def _use_suggestion(self, message_input: ft.TextField, suggestion: str) -> None:
        if suggestion == "Modo simples":
            self._set_mode("simples")
            return
        if suggestion == "Modo técnico":
            self._set_mode("técnico")
            return
        message_input.value = suggestion
        message_input.focus()
        self.page.update()

    def _set_mode(self, mode: str) -> None:
        self.response_mode = mode
        self.mode_label.value = f"Modo atual: {mode}"
        self.page.update()

    def _send_message(self, message_input: ft.TextField, chat_list: ft.ListView) -> None:
        text = (message_input.value or "").strip()
        if not text:
            return

        user_message = ChatMessage(role="user", content=text)
        self.messages.append(user_message)
        chat_list.controls.append(self._message_bubble(user_message))
        message_input.value = ""
        self.page.update()

        thinking = self._thinking_bubble()
        chat_list.controls.append(thinking)
        self.page.update()

        agent_text = text if self.ai_service.pending_action else f"{text}\n\nModo preferido: {self.response_mode}"
        assistant_message = self.ai_service.generate_reply(agent_text, self.messages, self.db)
        self.messages.append(assistant_message)
        if thinking in chat_list.controls:
            chat_list.controls.remove(thinking)
        chat_list.controls.append(self._message_bubble(assistant_message))
        self.page.update()
        self._handle_agent_ui_action()

    def _handle_agent_ui_action(self) -> None:
        result = self.ai_service.last_result
        if not result or result.action != "open_focus_mode":
            return
        task = (result.updated_data or {}).get("task", {})
        FocusTimerModal(self.page, self.db, subject=task.get("subject")).open()

    def _message_max_width(self) -> int:
        page_width = self.page.width or 390
        content_width = min(self.max_content_width, max(320, int(page_width) - 48))
        return max(240, content_width - 92)

    def _thinking_bubble(self) -> ft.Control:
        return ft.Row(
            alignment=ft.MainAxisAlignment.START,
            vertical_alignment=ft.CrossAxisAlignment.END,
            spacing=8,
            controls=[
                self._study_avatar(),
                ft.Container(
                    width=self._message_max_width(),
                    padding=ft.Padding(left=14, right=14, top=12, bottom=12),
                    border_radius=ft.BorderRadius(top_left=20, top_right=20, bottom_left=6, bottom_right=20),
                    bgcolor=Colors.CARD,
                    border=ft.border.all(1, "#28375E"),
                    content=ft.Row(
                        spacing=10,
                        controls=[
                            ft.ProgressRing(width=18, height=18, stroke_width=2, color=Colors.LAVENDER),
                            ft.Text("Study está pensando...", size=14, color=Colors.TEXT_PRIMARY),
                        ],
                    ),
                ),
            ],
        )

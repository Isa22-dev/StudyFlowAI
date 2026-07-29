from __future__ import annotations

import flet as ft

from studyflow_ai.components import scaffold, study_bubble, xp_snackbar
from studyflow_ai.core.constants import Spacing
from studyflow_ai.screens.base import BaseScreen


class MotivationScreen(BaseScreen):
    route = "/motivation"

    def build(self) -> ft.View:
        self.message = ft.Text("")
        content = ft.ListView(
            expand=True,
            spacing=16,
            padding=20,
            auto_scroll=False,
            controls=[
                study_bubble("Sem motivação também conta como dado. Vamos reduzir a carga, não a sua dignidade."),
                ft.ElevatedButton("Criar micro missão de 5 minutos", icon=ft.Icons.FAVORITE_ROUNDED, on_click=self._micro),
                self.message,
            ],
        )
        return scaffold("Sem motivação", self.route, content, self.router)

    def _micro(self, _):
        self.db.replace_schedule([
            {
                "day": "Hoje",
                "time": "Agora",
                "subject": "Micro missão",
                "task": "Abrir o material e estudar por 5 minutos.",
                "task_type": "foco leve",
                "xp_reward": 8,
            }
        ])
        self.db.add_xp(5, "micro missão acolhedora")
        self.page.snack_bar = xp_snackbar("+5 XP por começar pequeno")
        self.page.snack_bar.open = True
        self.message.value = "Study criou uma tarefa pequena. Só cinco minutos. Você não precisa vencer o dia inteiro."
        self.page.update()

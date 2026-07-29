from __future__ import annotations

import flet as ft

from studyflow_ai.components import ProgressCard, scaffold, study_bubble, xp_snackbar
from studyflow_ai.core.constants import Spacing
from studyflow_ai.screens.base import BaseScreen
from studyflow_ai.services.goal_service import GoalService


class GoalsScreen(BaseScreen):
    route = "/goals"

    def build(self) -> ft.View:
        self.goal_service = GoalService(self.db)
        content = ft.ListView(
            expand=True,
            spacing=16,
            padding=20,
            auto_scroll=False,
            controls=[
                study_bubble("Metas deixam o dia menor e mais vencível."),
                *[self._goal_card(goal) for goal in self.goal_service.get_goals()],
            ],
        )
        return scaffold("Metas", self.route, content, self.router)

    def _goal_card(self, goal: dict) -> ft.Control:
        value = 0 if goal["target"] == 0 else min(goal["progress"] / goal["target"], 1)
        card = ProgressCard(goal["title"], value, f"{goal['progress']}/{goal['target']} • +{goal['reward_xp']} XP")
        card.content.controls.append(
            ft.ElevatedButton(
                "Resgatar" if not goal["completed"] else "Concluída",
                disabled=goal["completed"] or goal["progress"] < goal["target"],
                on_click=lambda e, goal_id=goal["id"]: self._complete(goal_id),
            )
        )
        return card

    def _complete(self, goal_id: int):
        earned = self.goal_service.complete_goal(goal_id)
        if earned:
            self.page.snack_bar = xp_snackbar(f"+{earned} XP por meta")
            self.page.snack_bar.open = True
        self.router.go(self.route)

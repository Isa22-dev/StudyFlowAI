from __future__ import annotations

import flet as ft

from studyflow_ai.components import make_hover_lift, mascot_card, scaffold, xp_snackbar
from studyflow_ai.core.constants import Colors, Radius, Spacing, Typography
from studyflow_ai.screens.base import BaseScreen
from studyflow_ai.services.mission_service import MissionService
from studyflow_ai.services.goal_service import GoalService
from studyflow_ai.services.revision_service import RevisionService
from studyflow_ai.services.review_engine import ReviewEngine


class ReviewScreen(BaseScreen):
    route = "/review"

    def __init__(self, page: ft.Page, router, db):
        super().__init__(page, router, db)
        self.engine = ReviewEngine()
        self.revision_service = RevisionService(db)
        self.mission_service = MissionService(db)
        self.cards_column = ft.Column(spacing=Spacing.MD)
        self.feedback = ft.Text("", style=Typography.CAPTION)

    def build(self) -> ft.View:
        self._refresh_cards()
        content = ft.ListView(
            expand=True,
            spacing=16,
            padding=20,
            auto_scroll=False,
            controls=[
                mascot_card("Revisão ativa com repetição espaçada: fácil em 3 dias, médio amanhã, difícil hoje."),
                self.feedback,
                self.cards_column,
            ],
        )
        return scaffold("Revisão", self.route, content, self.router)

    def _refresh_cards(self) -> None:
        cards = self.db.get_due_flashcards()
        revisions = self.revision_service.get_pending_revisions()
        controls = [self._revision_card(revision) for revision in revisions]
        controls.extend(self._flashcard(card) for card in cards)
        self.cards_column.controls = controls or [
            ft.Container(
                padding=Spacing.LG,
                border_radius=Radius.LG,
                bgcolor=Colors.SURFACE,
                content=ft.Text("Nenhum flashcard pendente agora. Volte mais tarde.", color=Colors.TEXT_MUTED),
            )
        ]

    def _revision_card(self, revision: dict) -> ft.Container:
        card = ft.Container(
            padding=Spacing.LG,
            border_radius=Radius.LG,
            bgcolor="#202C4E",
            border=ft.border.all(1, Colors.LAVENDER),
            animate=ft.Animation(240, ft.AnimationCurve.EASE_OUT),
            animate_scale=ft.Animation(180, ft.AnimationCurve.EASE_OUT),
            content=ft.Column(
                spacing=Spacing.SM,
                controls=[
                    ft.Text(revision["subject"], color=Colors.LAVENDER, weight=ft.FontWeight.W_800),
                    ft.Text(revision["title"], size=16, weight=ft.FontWeight.W_700),
                    ft.Text(f"Vence em {revision['due_date']}", style=Typography.CAPTION),
                    ft.ElevatedButton(
                        f"Concluir revisão +{revision['xp_reward']} XP",
                        on_click=lambda e, revision_id=revision["id"]: self._complete_revision(revision_id),
                    ),
                ],
            ),
        )
        return make_hover_lift(card)

    def _flashcard(self, card: dict) -> ft.Container:
        answer = ft.Text("", color=Colors.LAVENDER)

        def show_answer(_event):
            answer.value = card["back"]
            self.page.update()

        card = ft.Container(
            padding=Spacing.LG,
            border_radius=Radius.LG,
            bgcolor=Colors.CARD,
            border=ft.border.all(1, Colors.BORDER),
            animate=ft.Animation(240, ft.AnimationCurve.EASE_OUT),
            animate_scale=ft.Animation(180, ft.AnimationCurve.EASE_OUT),
            content=ft.Column(
                spacing=Spacing.SM,
                controls=[
                    ft.Text(card["subject"], color=Colors.LAVENDER, weight=ft.FontWeight.W_700),
                    ft.Text(card["front"], size=17, weight=ft.FontWeight.W_800),
                    answer,
                    ft.Row(
                        wrap=True,
                        spacing=Spacing.SM,
                        controls=[
                            ft.OutlinedButton("Ver resposta", icon=ft.Icons.VISIBILITY_ROUNDED, on_click=show_answer),
                            ft.ElevatedButton("Fácil", on_click=lambda e, card_id=card["id"]: self._review(card_id, "fácil")),
                            ft.ElevatedButton("Médio", on_click=lambda e, card_id=card["id"]: self._review(card_id, "médio")),
                            ft.ElevatedButton("Difícil", on_click=lambda e, card_id=card["id"]: self._review(card_id, "difícil")),
                        ],
                    ),
                ],
            ),
        )
        return make_hover_lift(card)

    def _review(self, card_id: int, ease: str) -> None:
        self.db.review_flashcard(card_id, ease, self.engine.next_review_date(ease))
        self.db.add_xp(15, "flashcard revisado")
        self.mission_service.update_mission_progress("Revisar 3 flashcards")
        GoalService(self.db).update_goal_progress("revisions", 1)
        self.page.snack_bar = xp_snackbar("+15 XP por revisão")
        self.page.snack_bar.open = True
        self.feedback.value = f"Flashcard marcado como {ease}. Revisão reagendada."
        self._refresh_cards()
        self.page.update()

    def _complete_revision(self, revision_id: int) -> None:
        earned = self.revision_service.complete_revision(revision_id)
        if earned:
            self.mission_service.update_mission_progress("Revisar 3 flashcards")
            GoalService(self.db).update_goal_progress("revisions", 1)
            self.page.snack_bar = xp_snackbar(f"+{earned} XP por revisão concluída")
            self.page.snack_bar.open = True
        self.feedback.value = f"Revisão concluída. +{earned} XP."
        self._refresh_cards()
        self.page.update()

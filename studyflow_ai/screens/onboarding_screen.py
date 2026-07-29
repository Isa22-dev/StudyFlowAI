from __future__ import annotations

import flet as ft

from studyflow_ai.components import study_bubble
from studyflow_ai.core.constants import Colors, Radius, Spacing, Typography
from studyflow_ai.screens.base import BaseScreen
from studyflow_ai.services.schedule_service import ScheduleService


GOALS = ["vestibular", "faculdade", "concurso", "programação", "melhorar notas", "produtividade"]
TIMES = ["30min", "1h", "2h", "3h+"]
DAYS = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]
CHALLENGES = ["foco", "organização", "procrastinação", "memorização", "revisão"]


class OnboardingScreen(BaseScreen):
    route = "/onboarding"

    def __init__(self, page: ft.Page, router, db):
        super().__init__(page, router, db)
        self.step = 0
        self.data = {
            "goal": "",
            "daily_time": "",
            "available_days": set(["segunda", "quarta", "sexta"]),
            "day_offs": set(["sábado"]),
            "unavailable_days": set(["domingo"]),
            "subjects": [],
            "biggest_challenge": "",
        }
        self.body = ft.Column(expand=True, spacing=Spacing.MD)

    def build(self) -> ft.View:
        self._render_step()
        return ft.View(
            route=self.route,
            bgcolor=Colors.BG,
            padding=Spacing.LG,
            controls=[
                ft.SafeArea(
                    expand=True,
                    content=ft.Column(
                        expand=True,
                        spacing=Spacing.MD,
                        controls=[
                            ft.Text("Configure seu StudyFlow", style=Typography.DISPLAY),
                            self.body,
                            self._footer(),
                        ],
                    ),
                )
            ],
        )

    def _render_step(self) -> None:
        builders = [self._goal_step, self._time_step, self._days_step, self._subjects_step, self._challenge_step]
        self.body.controls = [study_bubble("Vou montar um fluxo inteligente com base no seu perfil."), builders[self.step]()]

    def _choice_card(self, label: str, selected: bool, on_click) -> ft.Container:
        return ft.Container(
            padding=Spacing.MD,
            border_radius=Radius.MD,
            bgcolor="#24345A" if selected else Colors.SURFACE,
            border=ft.border.all(1, Colors.LAVENDER if selected else Colors.BORDER),
            ink=True,
            on_click=on_click,
            content=ft.Text(label.title(), weight=ft.FontWeight.W_700),
        )

    def _goal_step(self) -> ft.Control:
        return self._step_card("Qual é seu objetivo?", [
            self._choice_card(goal, self.data["goal"] == goal, lambda e, goal=goal: self._set("goal", goal))
            for goal in GOALS
        ])

    def _time_step(self) -> ft.Control:
        return self._step_card("Quanto tempo por dia?", [
            self._choice_card(time, self.data["daily_time"] == time, lambda e, time=time: self._set("daily_time", time))
            for time in TIMES
        ])

    def _days_step(self) -> ft.Control:
        controls = []
        for day in DAYS:
            status = self._day_status(day)
            controls.append(self._choice_card(f"{day} • {status}", status != "indisponível", lambda e, day=day: self._cycle_day(day)))
        return self._step_card("Quais dias você tem disponíveis?", controls)

    def _subjects_step(self) -> ft.Control:
        subject = ft.TextField(label="Matéria", border_radius=14)
        plan = ft.TextField(label="O que deseja estudar?", border_radius=14)
        difficulty = ft.Dropdown(
            label="Dificuldade",
            value="média",
            options=[ft.dropdown.Option("fácil"), ft.dropdown.Option("média"), ft.dropdown.Option("difícil")],
            border_radius=14,
        )
        added = ft.Text(", ".join(item["subject"] for item in self.data["subjects"]) or "Nenhuma matéria ainda.", color=Colors.TEXT_MUTED)
        return self._step_card("Adicione suas matérias", [
            subject,
            plan,
            difficulty,
            ft.ElevatedButton("Adicionar", icon=ft.Icons.ADD_ROUNDED, on_click=lambda e: self._add_subject(subject, plan, difficulty, added)),
            added,
        ])

    def _challenge_step(self) -> ft.Control:
        return self._step_card("Qual sua maior dificuldade?", [
            self._choice_card(challenge, self.data["biggest_challenge"] == challenge, lambda e, challenge=challenge: self._set("biggest_challenge", challenge))
            for challenge in CHALLENGES
        ])

    def _step_card(self, title: str, controls: list[ft.Control]) -> ft.Container:
        return ft.Container(
            expand=True,
            padding=Spacing.LG,
            border_radius=Radius.LG,
            bgcolor=Colors.SURFACE,
            border=ft.border.all(1, Colors.BORDER),
            content=ft.ListView(
                expand=True,
                spacing=16,
                padding=20,
                auto_scroll=False,
                controls=[ft.Text(title, style=Typography.SUBTITLE), *controls],
            ),
        )

    def _footer(self) -> ft.Row:
        return ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[
                ft.OutlinedButton("Voltar", disabled=self.step == 0, on_click=lambda e: self._move(-1)),
                ft.ElevatedButton("Finalizar" if self.step == 4 else "Continuar", on_click=lambda e: self._finish() if self.step == 4 else self._move(1)),
            ],
        )

    def _set(self, key: str, value: str) -> None:
        self.data[key] = value
        self._render_step()
        self.page.update()

    def _move(self, amount: int) -> None:
        self.step = max(0, min(4, self.step + amount))
        self._render_step()
        self.page.update()

    def _day_status(self, day: str) -> str:
        if day in self.data["day_offs"]:
            return "folga"
        if day in self.data["unavailable_days"]:
            return "indisponível"
        return "disponível"

    def _cycle_day(self, day: str) -> None:
        current = self._day_status(day)
        for key in ("available_days", "day_offs", "unavailable_days"):
            self.data[key].discard(day)
        target = {"disponível": "day_offs", "folga": "unavailable_days", "indisponível": "available_days"}[current]
        self.data[target].add(day)
        self._render_step()
        self.page.update()

    def _add_subject(self, subject, plan, difficulty, added) -> None:
        if not (subject.value or "").strip():
            return
        self.data["subjects"].append({"subject": subject.value, "plan": plan.value or "", "difficulty": difficulty.value})
        added.value = ", ".join(item["subject"] for item in self.data["subjects"])
        subject.value = ""
        plan.value = ""
        self.page.update()

    def _finish(self) -> None:
        subjects = ", ".join(item["subject"] for item in self.data["subjects"]) or "Matemática, Programação"
        available = ", ".join(sorted(self.data["available_days"] | self.data["day_offs"]))
        self.db.save_preferences({
            "goal": self.data["goal"],
            "daily_time": self.data["daily_time"],
            "available_days": ", ".join(sorted(self.data["available_days"])),
            "day_offs": ", ".join(sorted(self.data["day_offs"])),
            "unavailable_days": ", ".join(sorted(self.data["unavailable_days"])),
            "subjects": subjects,
            "biggest_challenge": self.data["biggest_challenge"],
        })
        ScheduleService(self.db).generate_weekly_schedule({
            "subjects": subjects,
            "days": available,
            "free_hours": "19:00",
            "difficulty": ", ".join(f"{item['subject']} {item['difficulty']}" for item in self.data["subjects"]),
            "exam_dates": "",
            "block_minutes": 25,
        })
        self.router.go("/dashboard")

from __future__ import annotations

import flet as ft

from studyflow_ai.components import SubjectProgressCard, scaffold
from studyflow_ai.core.constants import Colors, Radius, Shadows, Spacing, Typography
from studyflow_ai.screens.base import BaseScreen
from studyflow_ai.services.profile_state import AVATARS


SUGGESTIONS = {
    "Ensino Médio": ["Matemática", "Português", "História", "Geografia", "Biologia", "Física", "Química", "Inglês", "Redação"],
    "Ensino Superior": ["Programação", "Banco de Dados", "Algoritmos", "Engenharia de Software", "IA", "Estatística", "Cálculo", "Redes", "UX/UI"],
}
DAY_STATUS_COLORS = {
    "Disponível": Colors.NEON_BLUE,
    "Folga": Colors.LAVENDER,
    "Indisponível": Colors.TEXT_DISABLED,
}
STUDY_TIME_OPTIONS = ["30 min", "1 hora", "2 horas", "3 horas", "Mais de 3 horas"]


class ProfileScreen(BaseScreen):
    route = "/profile"

    def __init__(self, page: ft.Page, router, db):
        super().__init__(page, router, db)
        self.state = router.profile_state
        self.subjects = []
        self.subjects.extend(self._load_subjects())
        self._sync_state_subjects()
        self.content = ft.ListView(expand=True, spacing=16, padding=20, auto_scroll=False)
        self.feedback = ft.Text("", style=Typography.CAPTION)
        self.subjects_row = ft.Row(wrap=True, spacing=Spacing.SM, run_spacing=Spacing.SM)

    def build(self) -> ft.View:
        self._refresh_content()
        return scaffold("Perfil", self.route, self.content, self.router)

    def _refresh_content(self) -> None:
        progress = self.db.get_progress()
        self.content.controls = [
            self._profile_header(progress),
            self._subjects_summary(),
            self._availability_card(),
            self._study_time_card(),
            self.feedback,
            ft.Text("Progresso por matéria", style=Typography.SUBTITLE),
            *self._build_progress_cards(),
            ft.Container(height=8),
        ]

    def _profile_header(self, progress) -> ft.Container:
        avatar = AVATARS[self.state.selected_avatar][1]
        return ft.Container(
            padding=Spacing.LG,
            border_radius=Radius.LG,
            gradient=ft.LinearGradient(colors=Colors.GRADIENT_CARD),
            border=ft.border.all(1, Colors.BORDER),
            shadow=Shadows.ELEVATED,
            content=ft.Row(
                spacing=Spacing.LG,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Container(
                        width=78,
                        height=78,
                        border_radius=39,
                        alignment=ft.alignment.center,
                        gradient=ft.LinearGradient(colors=[Colors.NEON_BLUE, Colors.NEON_PURPLE]),
                        content=ft.Text(avatar, size=40),
                    ),
                    ft.Column(
                        expand=True,
                        spacing=Spacing.SM,
                        controls=[
                            ft.Text(progress.username, size=22, weight=ft.FontWeight.W_800),
                            ft.Text(
                                f"Nível {progress.level} • {progress.xp}/{progress.xp_next} XP • {progress.streak} dias",
                                style=Typography.CAPTION,
                            ),
                            ft.ElevatedButton("Alterar avatar", icon=ft.Icons.FACE_ROUNDED, on_click=self._open_avatar_dialog),
                        ],
                    ),
                ],
            ),
        )

    def _subjects_summary(self) -> ft.Container:
        self.subjects_row = ft.Row(
            wrap=True,
            spacing=Spacing.SM,
            run_spacing=Spacing.SM,
            controls=self._build_subject_cards(),
        )

        return ft.Container(
            padding=Spacing.LG,
            border_radius=Radius.LG,
            bgcolor=Colors.SURFACE,
            border=ft.border.all(1, Colors.BORDER),
            content=ft.Column(
                spacing=Spacing.MD,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Text("Minhas matérias", style=Typography.SUBTITLE),
                            ft.ElevatedButton("Adicionar matéria", icon=ft.Icons.ADD_ROUNDED, on_click=self._open_subject_dialog),
                        ],
                    ),
                    self.subjects_row,
                ],
            ),
        )

    def _build_subject_cards(self) -> list[ft.Control]:
        if not self.subjects:
            return [ft.Text("Nenhuma matéria adicionada ainda.", color=Colors.TEXT_MUTED)]

        return [self._subject_chip(subject) for subject in self.subjects]

    def _subject_chip(self, subject: dict) -> ft.Container:
        progress = int(float(subject.get("progress", 0)) * 100)
        return ft.Container(
            padding=ft.Padding(12, 8, 8, 8),
            border_radius=Radius.MD,
            bgcolor="#1B2A4A",
            border=ft.border.all(1, Colors.BORDER),
            shadow=Shadows.CARD,
            content=ft.Row(
                spacing=Spacing.SM,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Column(
                        spacing=2,
                        controls=[
                            ft.Text(subject["name"], size=12, weight=ft.FontWeight.W_800, color=Colors.TEXT_PRIMARY),
                            ft.Text(f'{subject["level"]} • {subject["xp"]} XP • {progress}%', size=10, color=Colors.TEXT_MUTED),
                        ],
                    ),
                    ft.IconButton(
                        icon=ft.Icons.DELETE_OUTLINE_ROUNDED,
                        icon_size=18,
                        icon_color=Colors.TEXT_MUTED,
                        tooltip="Excluir matéria",
                        on_click=lambda e, name=subject["name"]: self._delete_subject(name),
                    ),
                ],
            ),
        )

    def _availability_card(self) -> ft.Container:
        return ft.Container(
            padding=Spacing.LG,
            border_radius=Radius.LG,
            bgcolor=Colors.SURFACE,
            border=ft.border.all(1, Colors.BORDER),
            content=ft.Column(
                spacing=Spacing.MD,
                controls=[
                    ft.Text("Minha disponibilidade", style=Typography.SUBTITLE),
                    ft.Row(
                        wrap=True,
                        spacing=Spacing.SM,
                        run_spacing=Spacing.SM,
                        controls=[self._day_button(day, status) for day, status in self.state.weekly_availability.items()],
                    ),
                ],
            ),
        )

    def _study_time_card(self) -> ft.Container:
        normal = ft.Dropdown(
            label="Quanto tempo você pode estudar em dias normais?",
            value=self.state.normal_study_time,
            options=[ft.dropdown.Option(option) for option in STUDY_TIME_OPTIONS],
            border_radius=14,
            on_select=lambda e: self._save_study_times(normal.value, day_off.value),
        )
        day_off = ft.Dropdown(
            label="Quanto tempo você pode estudar em dias de folga?",
            value=self.state.day_off_study_time,
            options=[ft.dropdown.Option(option) for option in STUDY_TIME_OPTIONS],
            border_radius=14,
            on_select=lambda e: self._save_study_times(normal.value, day_off.value),
        )
        return ft.Container(
            padding=Spacing.LG,
            border_radius=Radius.LG,
            bgcolor=Colors.SURFACE,
            border=ft.border.all(1, Colors.BORDER),
            content=ft.Column(spacing=Spacing.MD, controls=[ft.Text("Tempo de estudo", style=Typography.SUBTITLE), normal, day_off]),
        )

    def _day_button(self, day: str, status: str) -> ft.Container:
        color = DAY_STATUS_COLORS[status]
        return ft.Container(
            width=104,
            padding=Spacing.SM,
            border_radius=Radius.MD,
            bgcolor="#1B2A4A" if status != "Indisponível" else Colors.FIELD,
            border=ft.border.all(1, color),
            ink=True,
            on_click=lambda e, day=day: self._cycle_day(day),
            content=ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=Spacing.XS,
                controls=[
                    ft.Text(day, size=12, weight=ft.FontWeight.W_800),
                    ft.Text(status, size=10, color=color),
                ],
            ),
        )

    def _build_progress_cards(self) -> list[ft.Control]:
        if not self.subjects:
            return [
                ft.Container(
                    padding=Spacing.LG,
                    border_radius=Radius.LG,
                    bgcolor=Colors.SURFACE,
                    content=ft.Text("Adicione matérias para acompanhar o progresso.", color=Colors.TEXT_MUTED),
                )
            ]
        return [SubjectProgressCard(subject["name"], self.state.get_subject_progress(subject["name"])) for subject in self.subjects]

    def _open_avatar_dialog(self, _event) -> None:
        dialog = ft.AlertDialog(
            modal=False,
            bgcolor=Colors.SURFACE,
            title=ft.Text("Escolha seu avatar", style=Typography.SUBTITLE),
            content=ft.Row(
                wrap=True,
                spacing=Spacing.SM,
                run_spacing=Spacing.SM,
                controls=[
                    self._avatar_option(dialog_id, label, emoji)
                    for dialog_id, (label, emoji) in AVATARS.items()
                ],
            ),
            actions=[ft.TextButton("Cancelar", on_click=self._close_avatar_dialog)],
        )
        self.avatar_dialog = dialog
        self.page.dialog = dialog
        self._show_dialog(dialog)

    def _avatar_option(self, avatar_id: str, label: str, emoji: str) -> ft.Container:
        selected = avatar_id == self.state.selected_avatar
        return ft.Container(
            width=96,
            padding=Spacing.SM,
            border_radius=Radius.LG,
            bgcolor="#24345A" if selected else Colors.CARD,
            border=ft.border.all(1, Colors.LAVENDER if selected else Colors.BORDER),
            ink=True,
            on_click=lambda e, avatar_id=avatar_id: self._select_avatar(avatar_id),
            content=ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=Spacing.XS,
                controls=[ft.Text(emoji, size=32), ft.Text(label, size=11, text_align=ft.TextAlign.CENTER)],
            ),
        )

    def _open_subject_dialog(self, _event) -> None:
        subject_input = ft.TextField(label="Digite o nome da matéria", border_radius=14)
        plan_input = ft.TextField(label="O que você está planejando estudar?", border_radius=14, multiline=True, min_lines=2, max_lines=3)
        level_select = ft.Dropdown(
            label="Nível",
            value="Ensino Médio",
            options=[ft.dropdown.Option("Ensino Médio"), ft.dropdown.Option("Ensino Superior")],
            border_radius=14,
        )
        suggestions_row = ft.Row(wrap=True, spacing=Spacing.SM, run_spacing=Spacing.SM)

        def save_subject(_event) -> None:
            name = (subject_input.value or "").strip()
            plan = (plan_input.value or "").strip()
            level = level_select.value or "Ensino Médio"

            if not name:
                subject_input.error_text = "Digite o nome da matéria."
                self.feedback.value = "Digite o nome da matéria antes de salvar."
                self.page.update()
                return

            subject_progress = self.state.get_subject_progress(name)
            existing = self._find_subject(name)
            subject_data = {
                "name": name,
                "plan": plan,
                "level": level,
                "progress": subject_progress.percent,
                "xp": subject_progress.xp,
            }
            if existing:
                existing.update(subject_data)
            else:
                self.subjects.append(subject_data)

            self._save_subject_to_state(subject_data)
            self._save_subject_to_db(subject_data)
            self.refresh_subjects()
            subject_input.value = ""
            subject_input.error_text = None
            plan_input.value = ""
            level_select.value = "Ensino Médio"
            self.feedback.value = "Matéria adicionada ao perfil."
            dialog.open = False
            self.page.update()

        def fill_suggestions(level: str) -> None:
            suggestions_row.controls = [
                ft.OutlinedButton(subject, on_click=lambda e, subject=subject: self._fill_subject(subject_input, subject))
                for subject in SUGGESTIONS[level]
            ]

        def change_level(_event) -> None:
            fill_suggestions(level_select.value)
            self.page.update()

        level_select.on_change = change_level
        fill_suggestions(level_select.value)

        dialog = ft.AlertDialog(
            modal=True,
            scrollable=True,
            bgcolor=Colors.SURFACE,
            title=ft.Text("Adicionar matéria", style=Typography.SUBTITLE),
            content=ft.Column(
                width=330,
                spacing=Spacing.MD,
                controls=[
                    subject_input,
                    plan_input,
                    level_select,
                    ft.Text("Sugestões rápidas", style=Typography.CAPTION),
                    suggestions_row,
                ],
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: self._close_dialog(dialog)),
                ft.ElevatedButton(
                    "Salvar matéria",
                    icon=ft.Icons.SAVE_ROUNDED,
                    on_click=save_subject,
                ),
            ],
        )
        self._show_dialog(dialog)

    def refresh_subjects(self) -> None:
        self._sync_state_subjects()
        self.subjects_row.controls = self._build_subject_cards()
        self._refresh_content()

    def _load_subjects_from_state(self) -> list[dict]:
        subjects = []
        for name in self.state.selected_subjects:
            progress = self.state.get_subject_progress(name)
            subjects.append(
                {
                    "name": name,
                    "plan": self.state.subject_plans.get(name, ""),
                    "level": self.state.subject_levels.get(name, "Ensino Médio"),
                    "progress": progress.percent,
                    "xp": progress.xp,
                }
            )
        return subjects

    def _load_subjects(self) -> list[dict]:
        db_subjects = self._load_subjects_from_db()
        if db_subjects:
            return db_subjects

        state_subjects = self._load_subjects_from_state()
        for subject in state_subjects:
            self._save_subject_to_db(subject)
        return state_subjects

    def _ensure_profile_subjects_table(self, conn) -> None:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS profile_subjects (
                name TEXT PRIMARY KEY,
                plan TEXT NOT NULL DEFAULT '',
                level TEXT NOT NULL DEFAULT 'Ensino Médio',
                progress REAL NOT NULL DEFAULT 0,
                xp INTEGER NOT NULL DEFAULT 0
            )
            """
        )

    def _load_subjects_from_db(self) -> list[dict]:
        if not hasattr(self.db, "_connect"):
            return []
        with self.db._connect() as conn:
            self._ensure_profile_subjects_table(conn)
            rows = conn.execute(
                "SELECT name, plan, level, progress, xp FROM profile_subjects ORDER BY name"
            ).fetchall()
        return [dict(row) for row in rows]

    def _find_subject(self, name: str) -> dict | None:
        normalized = name.casefold()
        for subject in self.subjects:
            if subject["name"].casefold() == normalized:
                return subject
        return None

    def _save_subject_to_state(self, subject: dict) -> None:
        self.state.add_subject(subject["name"], subject["plan"], subject["level"])
        progress = self.state.get_subject_progress(subject["name"])
        subject["progress"] = progress.percent
        subject["xp"] = progress.xp

    def _save_subject_to_db(self, subject: dict) -> None:
        if not hasattr(self.db, "_connect"):
            return
        with self.db._connect() as conn:
            self._ensure_profile_subjects_table(conn)
            conn.execute(
                """
                INSERT INTO profile_subjects (name, plan, level, progress, xp)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(name) DO UPDATE SET
                    plan = excluded.plan,
                    level = excluded.level,
                    progress = excluded.progress,
                    xp = excluded.xp
                """,
                (subject["name"], subject["plan"], subject["level"], subject["progress"], subject["xp"]),
            )
            conn.execute(
                "INSERT OR IGNORE INTO subjects (name, xp, level, performance) VALUES (?, ?, ?, ?)",
                (subject["name"], subject["xp"], 1, subject["progress"]),
            )

    def _sync_state_subjects(self) -> None:
        names = [subject["name"] for subject in self.subjects]
        self.state.set_subjects(names)
        self.state.subject_plans = {subject["name"]: subject["plan"] for subject in self.subjects}
        self.state.subject_levels = {subject["name"]: subject["level"] for subject in self.subjects}

    def _delete_subject_from_db(self, name: str) -> None:
        if not hasattr(self.db, "_connect"):
            return
        with self.db._connect() as conn:
            self._ensure_profile_subjects_table(conn)
            conn.execute("DELETE FROM profile_subjects WHERE name = ?", (name,))
            conn.execute("DELETE FROM subjects WHERE name = ?", (name,))

    def _delete_subject(self, name: str) -> None:
        dialog = ft.AlertDialog(
            modal=True,
            bgcolor=Colors.SURFACE,
            title=ft.Text("Excluir matéria?"),
            content=ft.Text(f"O Study só remove {name} com sua confirmação."),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda e: self._close_dialog(dialog)),
                ft.ElevatedButton(
                    "Excluir matéria",
                    icon=ft.Icons.DELETE_OUTLINE_ROUNDED,
                    on_click=lambda e, subject_name=name: self._confirm_delete_subject(subject_name, dialog),
                ),
            ],
            actions_alignment=ft.MainAxisAlignment.END,
        )
        self._show_dialog(dialog)

    def _confirm_delete_subject(self, name: str, dialog: ft.AlertDialog) -> None:
        self.subjects = [subject for subject in self.subjects if subject["name"] != name]
        self.state.subject_plans.pop(name, None)
        self.state.subject_levels.pop(name, None)
        self._delete_subject_from_db(name)
        with self.db._connect() as conn:
            conn.execute(
                """
                INSERT INTO agent_action_history (action_type, status, summary, reason, payload, created_at)
                VALUES ('delete_subject', 'confirmed_executed', ?, 'Exclusão de matéria aprovada no perfil.', '{}', datetime('now'))
                """,
                (f"Study removeu a matéria {name} com confirmação.",),
            )
            conn.commit()
        self.feedback.value = f"Matéria removida: {name}."
        dialog.open = False
        self.refresh_subjects()
        self.page.update()

    def _show_dialog(self, dialog: ft.AlertDialog) -> None:
        if dialog not in self.page.overlay:
            self.page.overlay.append(dialog)
        dialog.open = True
        self.page.update()

    def _close_dialog(self, dialog: ft.AlertDialog) -> None:
        dialog.open = False
        self.page.update()

    def _close_avatar_dialog(self, _event=None) -> None:
        dialog = getattr(self, "avatar_dialog", None) or self.page.dialog
        if dialog:
            dialog.open = False
        self.page.update()

    def _select_avatar(self, avatar_id: str) -> None:
        self.state.set_avatar(avatar_id)
        self.feedback.value = "Avatar atualizado."
        self._refresh_content()
        self._close_avatar_dialog()
        self.page.update()

    def _fill_subject(self, field: ft.TextField, subject: str) -> None:
        field.value = subject
        field.focus()
        self.page.update()

    def _cycle_day(self, day: str) -> None:
        self.state.cycle_day_status(day)
        self.feedback.value = f"{day}: {self.state.weekly_availability[day]}."
        self._refresh_content()
        self.page.update()

    def _save_study_times(self, normal_time: str, day_off_time: str) -> None:
        self.state.set_study_times(normal_time, day_off_time)
        self.feedback.value = "Tempo de estudo atualizado."
        self.page.update()

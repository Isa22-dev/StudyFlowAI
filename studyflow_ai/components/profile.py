from __future__ import annotations

import flet as ft

from studyflow_ai.components.cards import premium_card
from studyflow_ai.core.constants import Colors, Radius, Shadows, Spacing, Typography
from studyflow_ai.services.profile_state import AVATARS, SUBJECTS_BY_CATEGORY, SubjectProgress


def ProfileHeader(progress, avatar: str) -> ft.Container:
    return premium_card(
        ft.Row(
            spacing=Spacing.LG,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Container(
                    width=76,
                    height=76,
                    border_radius=38,
                    alignment=ft.alignment.center,
                    gradient=ft.LinearGradient(colors=[Colors.NEON_BLUE, Colors.NEON_PURPLE]),
                    shadow=Shadows.NEON_PURPLE,
                    content=ft.Text(avatar, size=38),
                ),
                ft.Column(
                    expand=True,
                    spacing=Spacing.SM,
                    controls=[
                        ft.Text(progress.username, size=22, weight=ft.FontWeight.W_800, color=Colors.TEXT_PRIMARY),
                        ft.Text(
                            f"Nível {progress.level} • {progress.xp}/{progress.xp_next} XP • {progress.streak} dias de streak",
                            style=Typography.CAPTION,
                        ),
                        ft.ProgressBar(
                            value=0 if progress.xp_next == 0 else min(progress.xp / progress.xp_next, 1),
                            color=Colors.LAVENDER_NEON,
                            bgcolor=Colors.CARD_ELEVATED,
                            bar_height=9,
                            border_radius=Radius.PILL,
                        ),
                    ],
                ),
            ],
        )
    )


def AvatarSelector(selected_avatar: str, on_select) -> ft.Container:
    return premium_card(
        ft.Column(
            spacing=Spacing.MD,
            controls=[
                ft.Text("Escolha seu avatar", style=Typography.SUBTITLE),
                ft.Row(
                    spacing=Spacing.SM,
                    wrap=True,
                    controls=[
                        _avatar_option(avatar_id, label, emoji, selected_avatar, on_select)
                        for avatar_id, (label, emoji) in AVATARS.items()
                    ],
                ),
            ],
        ),
        elevated=False,
    )


def SubjectSelector(
    active_category: str,
    selected_subjects: set[str],
    on_category_change,
    on_subject_toggle,
    on_save,
) -> ft.Container:
    subjects = SUBJECTS_BY_CATEGORY[active_category]
    return premium_card(
        ft.Column(
            spacing=Spacing.MD,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Text("Minhas matérias", style=Typography.SUBTITLE),
                        ft.Text(f"{len(selected_subjects)} selecionadas", style=Typography.CAPTION),
                    ],
                ),
                ft.Row(
                    spacing=Spacing.SM,
                    controls=[
                        _category_button(category, category == active_category, on_category_change)
                        for category in SUBJECTS_BY_CATEGORY
                    ],
                ),
                ft.ResponsiveRow(
                    spacing=Spacing.SM,
                    run_spacing=Spacing.SM,
                    controls=[
                        ft.Container(
                            col={"xs": 6, "sm": 4},
                            content=_subject_card(subject, subject in selected_subjects, on_subject_toggle),
                        )
                        for subject in subjects
                    ],
                ),
                ft.ElevatedButton(
                    "Salvar matérias",
                    icon=ft.Icons.SAVE_ROUNDED,
                    on_click=on_save,
                    style=ft.ButtonStyle(
                        bgcolor={ft.ControlState.DEFAULT: Colors.NEON_BLUE},
                        color={ft.ControlState.DEFAULT: "#07101F"},
                        shape={ft.ControlState.DEFAULT: ft.RoundedRectangleBorder(radius=Radius.MD)},
                        padding={ft.ControlState.DEFAULT: ft.Padding(left=18, right=18, top=12, bottom=12)},
                    ),
                ),
            ],
        ),
        elevated=False,
    )


def SubjectProgressCard(subject: str, progress: SubjectProgress) -> ft.Container:
    percent = int(progress.percent * 100)
    return ft.Container(
        padding=Spacing.LG,
        border_radius=Radius.LG,
        bgcolor=Colors.CARD,
        border=ft.border.all(1, Colors.BORDER),
        shadow=Shadows.CARD,
        content=ft.Column(
            spacing=Spacing.SM,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Text(subject, size=15, weight=ft.FontWeight.W_800, color=Colors.TEXT_PRIMARY),
                        ft.Text(f"{percent}%", color=Colors.LAVENDER, weight=ft.FontWeight.W_700),
                    ],
                ),
                ft.Text(f"Nível {progress.level} • {progress.xp} XP", style=Typography.CAPTION),
                ft.ProgressBar(
                    value=progress.percent,
                    color=Colors.NEON_BLUE,
                    bgcolor=Colors.CARD_ELEVATED,
                    bar_height=9,
                    border_radius=Radius.PILL,
                ),
            ],
        ),
    )


def _avatar_option(avatar_id: str, label: str, emoji: str, selected_avatar: str, on_select) -> ft.Container:
    selected = avatar_id == selected_avatar
    return ft.Container(
        width=92,
        padding=Spacing.SM,
        border_radius=Radius.LG,
        bgcolor="#24345A" if selected else Colors.SURFACE,
        border=ft.border.all(1, Colors.LAVENDER if selected else Colors.BORDER),
        shadow=Shadows.NEON_PURPLE if selected else None,
        ink=True,
        on_click=lambda e, avatar_id=avatar_id: on_select(avatar_id),
        content=ft.Column(
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=Spacing.XS,
            controls=[
                ft.Text(emoji, size=30),
                ft.Text(label, size=11, color=Colors.TEXT_PRIMARY, text_align=ft.TextAlign.CENTER),
            ],
        ),
    )


def _category_button(category: str, selected: bool, on_click) -> ft.Control:
    button_cls = ft.ElevatedButton if selected else ft.OutlinedButton
    return button_cls(
        category,
        on_click=lambda e, category=category: on_click(category),
        style=ft.ButtonStyle(
            bgcolor={ft.ControlState.DEFAULT: Colors.NEON_PURPLE if selected else Colors.TRANSPARENT},
            color={ft.ControlState.DEFAULT: "#FFFFFF" if selected else Colors.LAVENDER},
            side={ft.ControlState.DEFAULT: ft.BorderSide(1, Colors.BORDER)},
            shape={ft.ControlState.DEFAULT: ft.RoundedRectangleBorder(radius=Radius.PILL)},
        ),
    )


def _subject_card(subject: str, selected: bool, on_toggle) -> ft.Container:
    return ft.Container(
        padding=Spacing.MD,
        border_radius=Radius.MD,
        bgcolor="#233962" if selected else Colors.SURFACE,
        border=ft.border.all(1, Colors.NEON_BLUE if selected else Colors.BORDER),
        shadow=Shadows.NEON_BLUE if selected else None,
        ink=True,
        on_click=lambda e, subject=subject: on_toggle(subject),
        content=ft.Row(
            spacing=Spacing.SM,
            controls=[
                ft.Icon(
                    ft.Icons.CHECK_CIRCLE_ROUNDED if selected else ft.Icons.CIRCLE_OUTLINED,
                    size=18,
                    color=Colors.LAVENDER_NEON if selected else Colors.TEXT_MUTED,
                ),
                ft.Text(subject, size=12, weight=ft.FontWeight.W_700, color=Colors.TEXT_PRIMARY),
            ],
        ),
    )

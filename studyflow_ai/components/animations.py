from __future__ import annotations

import flet as ft


FADE_IN = ft.Animation(350, ft.AnimationCurve.EASE_OUT)
SLIDE_IN = ft.Animation(420, ft.AnimationCurve.EASE_OUT_CUBIC)
HOVER = ft.Animation(180, ft.AnimationCurve.EASE_OUT)
BOUNCE = ft.Animation(260, ft.AnimationCurve.EASE_OUT_BACK)


def entrance_container(content: ft.Control, offset_y: float = 0.06, expand: bool | int | None = None) -> ft.Container:
    return ft.Container(
        expand=expand,
        opacity=0,
        offset=ft.Offset(0, offset_y),
        animate_opacity=FADE_IN,
        animate_offset=SLIDE_IN,
        content=content,
    )


def trigger_entrance(control: ft.Control) -> None:
    control.opacity = 1
    control.offset = ft.Offset(0, 0)
    control.update()


def make_hover_lift(control: ft.Container, selected_shadow=None, default_shadow=None) -> ft.Container:
    control.animate_scale = HOVER
    control.animate_opacity = HOVER
    control.scale = 1

    def on_hover(event):
        control.scale = 1.025 if event.data == "true" else 1
        if selected_shadow is not None:
            control.shadow = selected_shadow if event.data == "true" else default_shadow
        control.update()

    control.on_hover = on_hover
    return control


def xp_snackbar(message: str) -> ft.SnackBar:
    return ft.SnackBar(
        content=ft.Row(
            spacing=8,
            controls=[
                ft.Icon(ft.Icons.STARS_ROUNDED, color="#FFC857"),
                ft.Text(message),
            ],
        ),
        bgcolor="#182445",
        behavior=ft.SnackBarBehavior.FLOATING,
    )


def neon_loading(label: str = "Preparando seu fluxo") -> ft.Container:
    return ft.Container(
        padding=ft.Padding(14, 10, 14, 10),
        border_radius=999,
        bgcolor="#11182D",
        border=ft.border.all(1, "#2D3A63"),
        content=ft.Row(
            tight=True,
            spacing=10,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.ProgressRing(width=18, height=18, stroke_width=2, color="#C6B5FF"),
                ft.Text(label, size=12, color="#C6B5FF"),
            ],
        ),
    )

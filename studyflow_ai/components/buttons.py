from __future__ import annotations

import flet as ft

from studyflow_ai.components.effects import gradient
from studyflow_ai.core.constants import Colors, Radius, Shadows


def premium_button(text: str, icon: str | None = None, on_click=None) -> ft.Container:
    return ft.Container(
        border_radius=Radius.MD,
        gradient=gradient(),
        shadow=Shadows.NEON_BLUE,
        content=ft.ElevatedButton(
            text,
            icon=icon,
            on_click=on_click,
            style=ft.ButtonStyle(
                elevation={ft.ControlState.DEFAULT: 0, ft.ControlState.HOVERED: 0},
                bgcolor={ft.ControlState.DEFAULT: Colors.TRANSPARENT, ft.ControlState.HOVERED: "#FFFFFF14"},
                color={ft.ControlState.DEFAULT: "#FFFFFF"},
                shape={ft.ControlState.DEFAULT: ft.RoundedRectangleBorder(radius=Radius.MD)},
                padding={ft.ControlState.DEFAULT: ft.Padding(left=18, right=18, top=13, bottom=13)},
            ),
        ),
    )


def ghost_button(text: str, icon: str | None = None, on_click=None) -> ft.OutlinedButton:
    return ft.OutlinedButton(
        text,
        icon=icon,
        on_click=on_click,
        style=ft.ButtonStyle(
            color={ft.ControlState.DEFAULT: Colors.LAVENDER, ft.ControlState.HOVERED: Colors.TEXT_PRIMARY},
            side={ft.ControlState.DEFAULT: ft.BorderSide(1, Colors.BORDER)},
            shape={ft.ControlState.DEFAULT: ft.RoundedRectangleBorder(radius=Radius.MD)},
            bgcolor={ft.ControlState.HOVERED: "#1A2440"},
            padding={ft.ControlState.DEFAULT: ft.Padding(left=16, right=16, top=11, bottom=11)},
        ),
    )


def PrimaryButton(text: str, icon: str | None = None, on_click=None) -> ft.Container:
    return premium_button(text, icon, on_click)


def SecondaryButton(text: str, icon: str | None = None, on_click=None) -> ft.OutlinedButton:
    return ghost_button(text, icon, on_click)

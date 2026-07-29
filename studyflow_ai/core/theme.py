from __future__ import annotations

import flet as ft

from .constants import Colors, Radius, Typography


def build_theme() -> ft.Theme:
    return ft.Theme(
        color_scheme=ft.ColorScheme(
            primary=Colors.NEON_PURPLE,
            secondary=Colors.LAVENDER_NEON,
            surface=Colors.SURFACE,
            on_surface=Colors.TEXT_PRIMARY,
            error=Colors.DANGER,
            outline=Colors.BORDER,
        ),
        text_theme=ft.TextTheme(
            headline_large=Typography.DISPLAY,
            headline_medium=Typography.TITLE,
            title_large=Typography.SUBTITLE,
            body_large=Typography.BODY,
            body_medium=Typography.BODY,
            body_small=Typography.CAPTION,
            label_large=Typography.LABEL,
            label_medium=Typography.CAPTION,
        ),
        button_theme=ft.ButtonTheme(
            style=ft.ButtonStyle(
                color={ft.ControlState.DEFAULT: "#FFFFFF"},
                bgcolor={
                    ft.ControlState.DEFAULT: Colors.NEON_PURPLE,
                    ft.ControlState.HOVERED: Colors.LAVENDER_NEON,
                    ft.ControlState.DISABLED: Colors.TEXT_DISABLED,
                },
                shape={ft.ControlState.DEFAULT: ft.RoundedRectangleBorder(radius=Radius.MD)},
                padding={ft.ControlState.DEFAULT: ft.Padding(left=18, right=18, top=12, bottom=12)},
            )
        ),
        filled_button_theme=ft.FilledButtonTheme(
            style=ft.ButtonStyle(
                color={ft.ControlState.DEFAULT: "#FFFFFF"},
                bgcolor={ft.ControlState.DEFAULT: Colors.NEON_PURPLE, ft.ControlState.HOVERED: Colors.LAVENDER_NEON},
                shape={ft.ControlState.DEFAULT: ft.RoundedRectangleBorder(radius=Radius.MD)},
                padding={ft.ControlState.DEFAULT: ft.Padding(left=18, right=18, top=12, bottom=12)},
            )
        ),
        outlined_button_theme=ft.OutlinedButtonTheme(
            style=ft.ButtonStyle(
                color={
                    ft.ControlState.DEFAULT: Colors.LAVENDER,
                    ft.ControlState.HOVERED: Colors.TEXT_PRIMARY,
                },
                side={ft.ControlState.DEFAULT: ft.BorderSide(1, Colors.BORDER)},
                shape={ft.ControlState.DEFAULT: ft.RoundedRectangleBorder(radius=Radius.MD)},
                padding={ft.ControlState.DEFAULT: ft.Padding(left=16, right=16, top=11, bottom=11)},
            )
        ),
        scrollbar_theme=ft.ScrollbarTheme(thumb_color=Colors.LAVENDER_NEON),
    )

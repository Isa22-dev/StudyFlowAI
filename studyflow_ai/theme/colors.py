from __future__ import annotations

import flet as ft

from studyflow_ai.core.constants import Colors, Shadows, Typography
from studyflow_ai.core.theme import build_theme


DARK_NEON = {
    "background": "#070B16",
    "surface": "#11182A",
    "card": "#151E33",
    "primary": "#8B5CF6",
    "secondary": "#A855F7",
    "accent": "#C084FC",
    "text": "#F8FAFC",
    "muted_text": "#A5B4FC",
}

LAVENDER_FOCUS = {
    "background": "#FBF7FF",
    "surface": "#FFFFFF",
    "card": "#F1E8FF",
    "primary": "#7C3AED",
    "secondary": "#A855F7",
    "accent": "#C084FC",
    "text": "#2E1065",
    "muted_text": "#6B4A91",
}

THEMES = {
    "dark_neon": DARK_NEON,
    "lavender_focus": LAVENDER_FOCUS,
}


def get_theme(theme_name: str | None) -> dict[str, str]:
    return THEMES.get(theme_name or "dark_neon", DARK_NEON)


def set_current_theme(theme_name: str | None) -> dict[str, str]:
    theme = get_theme(theme_name)
    light = theme is LAVENDER_FOCUS

    Colors.BG = theme["background"]
    Colors.BG_ALT = theme["surface"]
    Colors.SURFACE = theme["surface"]
    Colors.SURFACE_ALT = theme["card"]
    Colors.CARD = theme["card"]
    Colors.CARD_ELEVATED = "#E7DAFF" if light else "#1B2742"
    Colors.FIELD = "#FFFFFF" if light else "#10172A"
    Colors.BORDER = "#E3D0FF" if light else "#2D3A63"
    Colors.BORDER_ACTIVE = theme["accent"]

    Colors.TEXT_PRIMARY = theme["text"]
    Colors.TEXT_SECONDARY = theme["muted_text"]
    Colors.TEXT_MUTED = theme["muted_text"]
    Colors.TEXT_DISABLED = "#A58AC2" if light else "#64708F"

    Colors.NEON_BLUE = theme["primary"]
    Colors.DEEP_BLUE = "#5B21B6" if light else "#1428A0"
    Colors.ELECTRIC_BLUE = theme["accent"]
    Colors.NEON_PURPLE = theme["secondary"]
    Colors.LAVENDER = theme["accent"]
    Colors.LAVENDER_NEON = theme["accent"]
    Colors.MAGENTA = "#C084FC" if light else "#FF70D9"
    Colors.SUCCESS = "#A855F7" if not light else "#7C3AED"

    Colors.GRADIENT_MAIN = [Colors.NEON_BLUE, Colors.NEON_PURPLE, Colors.LAVENDER_NEON]
    Colors.GRADIENT_SURFACE = [Colors.SURFACE, Colors.CARD]
    Colors.GRADIENT_CARD = [Colors.CARD, Colors.SURFACE]
    Colors.GRADIENT_PREMIUM = [Colors.NEON_BLUE, Colors.NEON_PURPLE]
    Colors.GRADIENT_DARK = [Colors.BG_ALT, Colors.BG]

    Typography.DISPLAY = ft.TextStyle(size=Typography.DISPLAY_SIZE, weight=ft.FontWeight.W_800, color=Colors.TEXT_PRIMARY, font_family=Typography.FONT_PRIMARY)
    Typography.TITLE = ft.TextStyle(size=Typography.TITLE_SIZE, weight=ft.FontWeight.W_800, color=Colors.TEXT_PRIMARY, font_family=Typography.FONT_PRIMARY)
    Typography.SUBTITLE = ft.TextStyle(size=Typography.SUBTITLE_SIZE, weight=ft.FontWeight.W_700, color=Colors.TEXT_PRIMARY, font_family=Typography.FONT_PRIMARY)
    Typography.BODY = ft.TextStyle(size=Typography.BODY_SIZE, color=Colors.TEXT_PRIMARY, font_family=Typography.FONT_PRIMARY)
    Typography.BODY_MUTED = ft.TextStyle(size=Typography.BODY_SIZE, color=Colors.TEXT_MUTED, font_family=Typography.FONT_PRIMARY)
    Typography.CAPTION = ft.TextStyle(size=Typography.CAPTION_SIZE, color=Colors.TEXT_MUTED, font_family=Typography.FONT_PRIMARY)
    Typography.LABEL = ft.TextStyle(size=Typography.CAPTION_SIZE, weight=ft.FontWeight.W_700, color=Colors.LAVENDER, font_family=Typography.FONT_PRIMARY)

    Shadows.CARD = ft.BoxShadow(blur_radius=18, color="#C084FC55" if light else "#8B5CF666", spread_radius=0.2)
    Shadows.ELEVATED = ft.BoxShadow(blur_radius=26, color="#A855F766" if light else "#A855F799", spread_radius=0.3)
    Shadows.NEON_BLUE = ft.BoxShadow(blur_radius=24, color=f"#{str(Colors.NEON_BLUE).lstrip('#')}66", spread_radius=0.4)
    Shadows.NEON_PURPLE = ft.BoxShadow(blur_radius=26, color=f"#{str(Colors.NEON_PURPLE).lstrip('#')}66", spread_radius=0.4)
    Shadows.SOFT = ft.BoxShadow(blur_radius=16, color="#D8C7FF99" if light else "#05081499", spread_radius=0.1)

    return theme


def apply_theme(page: ft.Page, theme_name: str | None, update: bool = True) -> dict[str, str]:
    theme = set_current_theme(theme_name)
    selected = "lavender_focus" if theme is LAVENDER_FOCUS else "dark_neon"
    page.bgcolor = theme["background"]
    page.window_bgcolor = theme["background"]
    page.theme_mode = ft.ThemeMode.LIGHT if selected == "lavender_focus" else ft.ThemeMode.DARK
    page.theme = build_theme()
    for view in page.views:
        view.bgcolor = theme["background"]
    if update:
        page.update()
    return theme

__all__ = ["Colors", "DARK_NEON", "LAVENDER_FOCUS", "THEMES", "apply_theme", "get_theme", "set_current_theme"]

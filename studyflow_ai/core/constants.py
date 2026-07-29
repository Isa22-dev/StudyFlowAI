from __future__ import annotations

import flet as ft


class Colors:
    BG = "#070B16"
    BG_ALT = "#0B1020"
    SURFACE = "#11182D"
    SURFACE_ALT = "#151E35"
    CARD = "#18213A"
    CARD_ELEVATED = "#1C2744"
    FIELD = "#10172A"
    BORDER = "#2D3A63"
    BORDER_ACTIVE = "#6E8BFF"

    TEXT_PRIMARY = "#EEF4FF"
    TEXT_SECONDARY = "#C7D2FE"
    TEXT_MUTED = "#99A7C7"
    TEXT_DISABLED = "#64708F"

    NEON_BLUE = "#8B5CF6"
    DEEP_BLUE = "#6D28D9"
    ELECTRIC_BLUE = "#C084FC"
    NEON_PURPLE = "#A855F7"
    LAVENDER = "#C084FC"
    LAVENDER_NEON = "#C084FC"
    MAGENTA = "#FF70D9"
    SUCCESS = "#A855F7"
    WARNING = "#FFC857"
    DANGER = "#FF6B8A"

    TRANSPARENT = "#00000000"

    GRADIENT_MAIN = [NEON_BLUE, NEON_PURPLE, LAVENDER_NEON]
    GRADIENT_SURFACE = ["#182445", "#11182D"]
    GRADIENT_CARD = ["#1B2542", "#131B30"]
    GRADIENT_PREMIUM = [NEON_BLUE, NEON_PURPLE]
    GRADIENT_DARK = [BG_ALT, BG]


class Typography:
    FONT_PRIMARY = "Primary"
    FONT_MONO = "Mono"

    DISPLAY_SIZE = 30
    TITLE_SIZE = 24
    SUBTITLE_SIZE = 18
    BODY_SIZE = 14
    CAPTION_SIZE = 12
    MICRO_SIZE = 10

    DISPLAY = ft.TextStyle(size=DISPLAY_SIZE, weight=ft.FontWeight.W_800, color=Colors.TEXT_PRIMARY, font_family=FONT_PRIMARY)
    TITLE = ft.TextStyle(size=TITLE_SIZE, weight=ft.FontWeight.W_800, color=Colors.TEXT_PRIMARY, font_family=FONT_PRIMARY)
    SUBTITLE = ft.TextStyle(size=SUBTITLE_SIZE, weight=ft.FontWeight.W_700, color=Colors.TEXT_PRIMARY, font_family=FONT_PRIMARY)
    BODY = ft.TextStyle(size=BODY_SIZE, color=Colors.TEXT_PRIMARY, font_family=FONT_PRIMARY)
    BODY_MUTED = ft.TextStyle(size=BODY_SIZE, color=Colors.TEXT_MUTED, font_family=FONT_PRIMARY)
    CAPTION = ft.TextStyle(size=CAPTION_SIZE, color=Colors.TEXT_MUTED, font_family=FONT_PRIMARY)
    LABEL = ft.TextStyle(size=CAPTION_SIZE, weight=ft.FontWeight.W_700, color=Colors.LAVENDER, font_family=FONT_PRIMARY)


class Radius:
    XS = 8
    SM = 12
    MD = 16
    LG = 20
    XL = 24
    PILL = 999


class Spacing:
    XS = 4
    SM = 8
    MD = 12
    LG = 16
    XL = 24
    XXL = 32


class Shadows:
    CARD = ft.BoxShadow(blur_radius=18, color="#8B5CF666", spread_radius=0.2)
    ELEVATED = ft.BoxShadow(blur_radius=26, color="#A855F799", spread_radius=0.3)
    NEON_BLUE = ft.BoxShadow(blur_radius=24, color="#8B5CF666", spread_radius=0.4)
    NEON_PURPLE = ft.BoxShadow(blur_radius=26, color="#A855F766", spread_radius=0.4)
    SOFT = ft.BoxShadow(blur_radius=16, color="#05081499", spread_radius=0.1)

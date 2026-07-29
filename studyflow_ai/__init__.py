from __future__ import annotations

import flet as ft


def _install_flet_compatibility() -> None:
    if not hasattr(ft.border, "all"):
        ft.border.all = lambda width, color: ft.Border(
            top=ft.BorderSide(width, color),
            right=ft.BorderSide(width, color),
            bottom=ft.BorderSide(width, color),
            left=ft.BorderSide(width, color),
        )

    if not hasattr(ft.padding, "symmetric"):
        ft.padding.symmetric = lambda horizontal=0, vertical=0: ft.Padding(
            left=horizontal,
            right=horizontal,
            top=vertical,
            bottom=vertical,
        )

    if not hasattr(ft.padding, "only"):
        ft.padding.only = lambda left=0, top=0, right=0, bottom=0: ft.Padding(
            left=left,
            top=top,
            right=right,
            bottom=bottom,
        )

    if not hasattr(ft.border_radius, "only"):
        ft.border_radius.only = lambda top_left=0, top_right=0, bottom_left=0, bottom_right=0: ft.BorderRadius(
            top_left=top_left,
            top_right=top_right,
            bottom_left=bottom_left,
            bottom_right=bottom_right,
        )

    alignment_aliases = {
        "top_left": ft.Alignment(-1, -1),
        "top_right": ft.Alignment(1, -1),
        "center_left": ft.Alignment(-1, 0),
        "center": ft.Alignment(0, 0),
        "center_right": ft.Alignment(1, 0),
        "bottom_left": ft.Alignment(-1, 1),
        "bottom_right": ft.Alignment(1, 1),
    }
    for name, value in alignment_aliases.items():
        if not hasattr(ft.alignment, name):
            setattr(ft.alignment, name, value)


_install_flet_compatibility()

from .app import StudyFlowApp

from __future__ import annotations

from studyflow_ai.utils.date_utils import parse_iso_date


def is_valid_iso_date(value: str) -> bool:
    return parse_iso_date(value) is not None


def has_text(value: str | None) -> bool:
    return bool((value or "").strip())

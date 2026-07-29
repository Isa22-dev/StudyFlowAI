from __future__ import annotations

from datetime import date, datetime


def parse_iso_date(value: str) -> date | None:
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        return None


def days_until(value: str) -> int:
    parsed = parse_iso_date(value)
    if not parsed:
        return 999
    return (parsed - date.today()).days

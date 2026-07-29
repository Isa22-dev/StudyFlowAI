from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Exam:
    subject: str
    title: str
    exam_date: str
    difficulty: str
    content: str


@dataclass(frozen=True)
class Mission:
    title: str
    description: str
    reward_xp: int
    progress: int
    target: int
    completed: bool


@dataclass(frozen=True)
class Revision:
    subject: str
    title: str
    due_date: str
    completed: bool

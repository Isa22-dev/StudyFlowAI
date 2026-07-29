from dataclasses import dataclass


@dataclass
class UserProgress:
    username: str
    level: int
    xp: int
    xp_next: int
    streak: int

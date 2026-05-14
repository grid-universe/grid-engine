from dataclasses import dataclass


@dataclass
class Clock:
    turn: int = 0
    turn_limit: int | None = None

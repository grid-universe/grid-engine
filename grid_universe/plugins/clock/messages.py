from dataclasses import dataclass


@dataclass(frozen=True)
class TurnLimitReached:
    turn: int

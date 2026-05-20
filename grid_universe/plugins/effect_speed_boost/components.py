from dataclasses import dataclass


@dataclass(frozen=True)
class GrantsSpeedBoost:
    move_budget: int


@dataclass(frozen=True)
class SpeedBoost:
    move_budget: int

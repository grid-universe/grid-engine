from dataclasses import dataclass


@dataclass(frozen=True)
class Reward:
    amount: int


@dataclass(frozen=True)
class Cost:
    amount: int

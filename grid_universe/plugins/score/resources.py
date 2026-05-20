from dataclasses import dataclass


@dataclass
class Score:
    value: int = 0


@dataclass
class StepCost:
    amount: int = 0

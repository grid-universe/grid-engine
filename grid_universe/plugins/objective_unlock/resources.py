from dataclasses import dataclass


@dataclass
class UnlockObjectiveState:
    enabled: bool = False
    satisfied: bool = False

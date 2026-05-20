from dataclasses import dataclass


@dataclass
class UnlockObjectiveState:
    enabled: bool = True
    satisfied: bool = False

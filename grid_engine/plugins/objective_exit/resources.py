from dataclasses import dataclass


@dataclass
class ExitObjectiveState:
    enabled: bool = True
    satisfied: bool = False

from dataclasses import dataclass


@dataclass
class ExitObjectiveState:
    enabled: bool = False
    satisfied: bool = False

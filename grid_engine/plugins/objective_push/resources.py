from dataclasses import dataclass


@dataclass
class PushObjectiveState:
    enabled: bool = True
    satisfied: bool = False

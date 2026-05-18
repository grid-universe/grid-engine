from dataclasses import dataclass


@dataclass
class PushObjectiveState:
    enabled: bool = False
    satisfied: bool = False

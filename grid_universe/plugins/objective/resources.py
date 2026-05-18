from dataclasses import dataclass, field
from typing import Protocol


class ObjectiveState(Protocol):
    enabled: bool
    satisfied: bool


@dataclass
class Objectives:
    states: dict[str, ObjectiveState] = field(default_factory=dict)

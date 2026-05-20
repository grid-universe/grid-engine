from dataclasses import dataclass

from grid_engine.core.entity import EntityID


@dataclass(frozen=True)
class Status:
    effect_ids: set[EntityID]


@dataclass(frozen=True)
class TimeLimit:
    amount: int


@dataclass(frozen=True)
class UsageLimit:
    amount: int

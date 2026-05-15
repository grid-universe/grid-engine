from dataclasses import dataclass, field

from grid_universe.core.entity import EntityID


@dataclass(frozen=True)
class PatrolMove:
    remaining_steps: int


@dataclass
class PatrolMoveState:
    pending: dict[EntityID, PatrolMove] = field(default_factory=dict)

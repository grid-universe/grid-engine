from dataclasses import dataclass, field

from grid_universe.core.entity import EntityID
from grid_universe.plugins.movement.actions import MoveAction


@dataclass(frozen=True)
class CardinalMove:
    action: MoveAction
    remaining_steps: int


@dataclass
class CardinalMoveState:
    pending: dict[EntityID, CardinalMove] = field(default_factory=dict)

from dataclasses import dataclass, field

from grid_engine.core.entity import EntityID
from grid_engine.plugins.movement.actions import MoveAction


@dataclass(frozen=True)
class WraparoundMove:
    action: MoveAction
    remaining_steps: int


@dataclass
class WraparoundMoveState:
    pending: dict[EntityID, WraparoundMove] = field(default_factory=dict)

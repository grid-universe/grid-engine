from dataclasses import dataclass, field

from grid_universe.core.entity import EntityID
from grid_universe.plugins.movement.actions import MoveAction


@dataclass(frozen=True)
class GravityMove:
    action: MoveAction
    remaining_action_steps: int


@dataclass
class GravityMoveState:
    pending: dict[EntityID, GravityMove] = field(default_factory=dict)

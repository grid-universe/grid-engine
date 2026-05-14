from dataclasses import dataclass, field

from grid_universe.core.entity import EntityID
from grid_universe.plugins.movement.actions import MoveAction


@dataclass(frozen=True)
class MirrorMove:
    action: MoveAction
    remaining_steps: int


@dataclass
class MirrorMoveState:
    pending: dict[EntityID, MirrorMove] = field(default_factory=dict)

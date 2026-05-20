from dataclasses import dataclass, field

from grid_engine.core.entity import EntityID
from grid_engine.plugins.movement.actions import MoveAction


@dataclass(frozen=True)
class SlipperyMove:
    action: MoveAction


@dataclass
class SlipperyMoveState:
    pending: dict[EntityID, SlipperyMove] = field(default_factory=dict)

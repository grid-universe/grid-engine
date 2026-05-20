from dataclasses import dataclass, field

from grid_engine.core.entity import EntityID
from grid_engine.plugins.movement.actions import MoveAction


@dataclass(frozen=True)
class WindyMove:
    action: MoveAction
    remaining_action_steps: int
    wind_pending: bool


@dataclass
class WindyMoveState:
    pending: dict[EntityID, WindyMove] = field(default_factory=dict)

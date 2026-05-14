from enum import StrEnum, auto

from grid_universe.plugins.agent.actions import WaitAction
from grid_universe.plugins.doorkey.actions import UseKeyAction
from grid_universe.plugins.movement.actions import MoveAction
from grid_universe.plugins.pickup.actions import PickupAction


class Action(StrEnum):
    """Public action adapter used by envs and examples."""

    UP = auto()
    DOWN = auto()
    LEFT = auto()
    RIGHT = auto()
    USE_KEY = auto()
    PICK_UP = auto()
    WAIT = auto()


def to_plugin_action(action: object) -> object:
    if not isinstance(action, Action):
        return action
    match action:
        case Action.UP:
            return MoveAction("up")
        case Action.DOWN:
            return MoveAction("down")
        case Action.LEFT:
            return MoveAction("left")
        case Action.RIGHT:
            return MoveAction("right")
        case Action.PICK_UP:
            return PickupAction()
        case Action.USE_KEY:
            return UseKeyAction()
        case Action.WAIT:
            return WaitAction()
    raise ValueError(f"Unsupported action: {action}")

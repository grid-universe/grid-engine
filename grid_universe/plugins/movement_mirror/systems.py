from grid_universe.core.world import World
from grid_universe.plugins.movement.actions import (
    DIRECTION_DELTAS,
    Direction,
    MoveAction,
)
from grid_universe.plugins.movement.ops import (
    continue_step_moves,
    start_step_moves,
)
from grid_universe.plugins.movement_mirror.resources import MirrorMove, MirrorMoveState
from grid_universe.plugins.position.components import Position

CONTINUE_MIRROR_MOVES_READER = "grid.movement_mirror.continue_moves"
BLOCKED_MIRROR_MOVES_READER = "grid.movement_mirror.blocked_moves"

MIRROR_DIRECTIONS: dict[Direction, Direction] = {
    "left": "right",
    "right": "left",
    "up": "up",
    "down": "down",
}


def _mirror_target(world: World, action: MoveAction, position: Position) -> Position:
    dx, dy = DIRECTION_DELTAS[MIRROR_DIRECTIONS[action.direction]]
    return Position(position.x + dx, position.y + dy)


def start_mirror_moves_system(world: World) -> None:
    start_step_moves(world, MirrorMoveState, MirrorMove, _mirror_target)


def continue_mirror_moves_system(world: World) -> None:
    continue_step_moves(
        world,
        MirrorMoveState,
        MirrorMove,
        _mirror_target,
        move_reader_id=CONTINUE_MIRROR_MOVES_READER,
        blocked_reader_id=BLOCKED_MIRROR_MOVES_READER,
    )

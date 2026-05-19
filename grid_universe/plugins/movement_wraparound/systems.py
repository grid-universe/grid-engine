from grid_universe.core.world import World
from grid_universe.plugins.movement.actions import MoveAction, action_delta
from grid_universe.plugins.movement.ops import (
    continue_step_moves,
    start_step_moves,
)
from grid_universe.plugins.movement_wraparound.resources import (
    WraparoundMove,
    WraparoundMoveState,
)
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.resources import GridConfig

CONTINUE_WRAPAROUND_MOVES_READER = "grid.movement_wraparound.continue_moves"
BLOCKED_WRAPAROUND_MOVES_READER = "grid.movement_wraparound.blocked_moves"


def _wraparound_target(
    world: World, action: MoveAction, position: Position
) -> Position:
    dx, dy = action_delta(action)
    grid = world.resources.get(GridConfig)
    return Position((position.x + dx) % grid.width, (position.y + dy) % grid.height)


def start_wraparound_moves_system(world: World) -> None:
    start_step_moves(world, WraparoundMoveState, WraparoundMove, _wraparound_target)


def continue_wraparound_moves_system(world: World) -> None:
    continue_step_moves(
        world,
        WraparoundMoveState,
        WraparoundMove,
        _wraparound_target,
        move_reader_id=CONTINUE_WRAPAROUND_MOVES_READER,
        blocked_reader_id=BLOCKED_WRAPAROUND_MOVES_READER,
    )

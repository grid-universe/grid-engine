from grid_universe.core.world import World
from grid_universe.plugins.movement.actions import MoveAction, action_delta
from grid_universe.plugins.movement.commands import (
    continue_step_moves,
    start_step_moves,
)
from grid_universe.plugins.movement_cardinal.resources import (
    CardinalMove,
    CardinalMoveState,
)
from grid_universe.plugins.position.components import Position


def _cardinal_target(world: World, action: MoveAction, position: Position) -> Position:
    dx, dy = action_delta(action)
    return Position(position.x + dx, position.y + dy)


def start_cardinal_moves_system(world: World) -> None:
    start_step_moves(world, CardinalMoveState, CardinalMove, _cardinal_target)


def continue_cardinal_moves_system(world: World) -> None:
    continue_step_moves(
        world,
        CardinalMoveState,
        CardinalMove,
        _cardinal_target,
        move_reader_id="grid.movement_cardinal.continue_moves",
        blocked_reader_id="grid.movement_cardinal.blocked_moves",
    )

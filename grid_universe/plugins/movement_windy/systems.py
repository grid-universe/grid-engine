import random

from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.plugins.agent.resources import AgentAction
from grid_universe.plugins.clock.resources import Clock
from grid_universe.plugins.movement.actions import MoveAction, action_delta
from grid_universe.plugins.movement.ops import cancel_move_continuations
from grid_universe.plugins.movement.messages import MoveBlocked, MoveSucceeded
from grid_universe.plugins.movement.intents import MoveIntent
from grid_universe.plugins.movement.resources import (
    MoveBudget,
)
from grid_universe.plugins.movement_windy.resources import WindyMove, WindyMoveState
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.queries import in_bounds
from grid_universe.plugins.position.resources import GridConfig

CONTINUE_WINDY_MOVES_READER = "grid.movement_windy.continue_moves"
BLOCKED_WINDY_MOVES_READER = "grid.movement_windy.blocked_moves"


def start_windy_moves_system(world: World) -> None:
    state = world.resources.get(WindyMoveState)
    state.pending.clear()

    context = world.resources.get(AgentAction)
    if not isinstance(context.action, MoveAction):
        return
    current = world.get(context.agent_id, Position)
    budget = world.resources.get(MoveBudget).count
    if current is None or budget <= 0:
        return
    _emit_base_move(world, context.agent_id, context.action, current, budget)


def continue_windy_moves_system(world: World) -> None:
    state = world.resources.get(WindyMoveState)
    if cancel_move_continuations(world, state.pending):
        return

    for message in world.messages.read(MoveSucceeded, CONTINUE_WINDY_MOVES_READER):
        move = state.pending.get(message.entity_id)
        if move is None:
            continue
        if move.wind_pending:
            wind_position = _wind_position(world, message.to_position)
            if wind_position is not None:
                state.pending[message.entity_id] = WindyMove(
                    move.action,
                    move.remaining_action_steps,
                    wind_pending=False,
                )
                world.intents.emit(
                    MoveIntent(message.entity_id, wind_position, require_agent=True)
                )
                continue
        remaining_steps = move.remaining_action_steps - 1
        if remaining_steps <= 0:
            state.pending.pop(message.entity_id, None)
            continue
        _emit_base_move(
            world, message.entity_id, move.action, message.to_position, remaining_steps
        )

    for blocked_message in world.messages.read(MoveBlocked, BLOCKED_WINDY_MOVES_READER):
        state.pending.pop(blocked_message.entity_id, None)


def _emit_base_move(
    world: World,
    entity_id: EntityID,
    action: MoveAction,
    current: Position,
    remaining_action_steps: int,
) -> None:
    target = _action_position(action, current)
    if not in_bounds(world.resources.get(GridConfig), target):
        world.resources.get(WindyMoveState).pending.pop(entity_id, None)
        return
    world.resources.get(WindyMoveState).pending[entity_id] = WindyMove(
        action,
        remaining_action_steps,
        wind_pending=True,
    )
    world.intents.emit(MoveIntent(entity_id, target, require_agent=True))


def _action_position(action: MoveAction, position: Position) -> Position:
    dx, dy = action_delta(action)
    return Position(position.x + dx, position.y + dy)


def _wind_position(world: World, position: Position) -> Position | None:
    grid = world.resources.get(GridConfig)
    seed = hash(
        (grid.seed if grid.seed is not None else 0, world.resources.get(Clock).turn)
    )
    rng = random.Random(seed)
    if rng.random() >= 0.3:
        return None
    wx, wy = rng.choice([(0, -1), (0, 1), (-1, 0), (1, 0)])
    wind_position = Position(position.x + wx, position.y + wy)
    return wind_position if in_bounds(grid, wind_position) else None

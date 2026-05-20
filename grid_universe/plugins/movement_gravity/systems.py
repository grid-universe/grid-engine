from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.plugins.agent.resources import AgentAction
from grid_universe.plugins.blocking.queries import is_position_blocked_for_entity
from grid_universe.plugins.blocking.resources import OccupancyIndex
from grid_universe.plugins.movement.actions import MoveAction, action_delta
from grid_universe.plugins.movement.ops import cancel_move_continuations
from grid_universe.plugins.movement.messages import MoveBlocked, MoveSucceeded
from grid_universe.plugins.movement.intents import MoveIntent
from grid_universe.plugins.movement.resources import (
    MoveBudget,
)
from grid_universe.plugins.movement_gravity.resources import (
    GravityMove,
    GravityMoveState,
)
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.queries import in_bounds
from grid_universe.plugins.position.resources import GridConfig

CONTINUE_GRAVITY_MOVES_READER = "grid.movement_gravity.continue_moves"
BLOCKED_GRAVITY_MOVES_READER = "grid.movement_gravity.blocked_moves"


def start_gravity_moves_system(world: World) -> None:
    state = world.resources.get(GravityMoveState)
    state.pending.clear()

    context = world.resources.get(AgentAction)
    if not isinstance(context.action, MoveAction):
        return
    current = world.get(context.agent_id, Position)
    budget = world.resources.get(MoveBudget).count
    if current is None or budget <= 0:
        return
    _emit_action_move(world, context.agent_id, context.action, current, budget)


def continue_gravity_moves_system(world: World) -> None:
    state = world.resources.get(GravityMoveState)
    if cancel_move_continuations(world, state.pending):
        return

    for message in world.messages.read(MoveSucceeded, CONTINUE_GRAVITY_MOVES_READER):
        move = state.pending.get(message.entity_id)
        if move is None:
            continue
        fall_to = _fall_position(world, message.entity_id, message.to_position)
        if fall_to is not None:
            world.intents.emit(
                MoveIntent(message.entity_id, fall_to, require_agent=True)
            )
            continue
        remaining_steps = move.remaining_action_steps - 1
        if remaining_steps <= 0:
            state.pending.pop(message.entity_id, None)
            continue
        _emit_action_move(
            world, message.entity_id, move.action, message.to_position, remaining_steps
        )

    for blocked_message in world.messages.read(
        MoveBlocked, BLOCKED_GRAVITY_MOVES_READER
    ):
        state.pending.pop(blocked_message.entity_id, None)


def _emit_action_move(
    world: World,
    entity_id: EntityID,
    action: MoveAction,
    current: Position,
    remaining_action_steps: int,
) -> None:
    target = _action_position(action, current)
    if not _can_move_to(world, entity_id, target):
        world.resources.get(GravityMoveState).pending.pop(entity_id, None)
        return
    world.resources.get(GravityMoveState).pending[entity_id] = GravityMove(
        action, remaining_action_steps
    )
    world.intents.emit(MoveIntent(entity_id, target, require_agent=True))


def _action_position(action: MoveAction, position: Position) -> Position:
    dx, dy = action_delta(action)
    return Position(position.x + dx, position.y + dy)


def _fall_position(
    world: World, entity_id: EntityID, position: Position
) -> Position | None:
    target = Position(position.x, position.y + 1)
    return target if _can_move_to(world, entity_id, target) else None


def _can_move_to(
    world: World,
    entity_id: EntityID,
    position: Position,
) -> bool:
    return in_bounds(world.resources.get(GridConfig), position) and (
        not is_position_blocked_for_entity(
            world.resources.get(OccupancyIndex), entity_id, position
        )
    )

from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.plugins.agent.resources import AgentAction
from grid_universe.plugins.blocking.resources import OccupancyIndex
from grid_universe.plugins.movement.actions import MoveAction, action_delta
from grid_universe.plugins.movement.events import MoveBlocked, MoveSucceeded
from grid_universe.plugins.movement.intents import MoveIntent
from grid_universe.plugins.movement.resources import (
    MoveBudget,
    ActiveMovementRule,
)
from grid_universe.plugins.movement_gravity.resources import (
    GravityMove,
    GravityMoveState,
)
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.queries import in_bounds
from grid_universe.plugins.position.resources import GridConfig


def start_gravity_movement_system(world: World) -> None:
    state = world.resources.get(GravityMoveState)
    state.pending.clear()

    context = world.resources.get(AgentAction)
    if not isinstance(context.action, MoveAction):
        return
    if world.resources.get(ActiveMovementRule).name != "gravity":
        return
    current = world.get(context.agent_id, Position)
    budget = world.resources.get(MoveBudget).count
    if current is None or budget <= 0:
        return
    _emit_action_move(world, context.agent_id, context.action, current, budget)


def continue_gravity_movement_system(world: World) -> None:
    state = world.resources.get(GravityMoveState)

    for event in world.events.read(MoveSucceeded, "grid.movement_gravity.continue"):
        move = state.pending.get(event.entity_id)
        if move is None:
            continue
        fall_to = _fall_position(world, event.to_position)
        if fall_to is not None:
            world.intents.emit(MoveIntent(event.entity_id, fall_to, require_agent=True))
            continue
        remaining_steps = move.remaining_action_steps - 1
        if remaining_steps <= 0:
            state.pending.pop(event.entity_id, None)
            continue
        _emit_action_move(
            world, event.entity_id, move.action, event.to_position, remaining_steps
        )

    for blocked_event in world.events.read(
        MoveBlocked, "grid.movement_gravity.blocked"
    ):
        state.pending.pop(blocked_event.entity_id, None)


def _emit_action_move(
    world: World,
    entity_id: EntityID,
    action: MoveAction,
    current: Position,
    remaining_action_steps: int,
) -> None:
    target = _action_position(action, current)
    if not _can_move_to(world, target, include_bodies=True):
        world.resources.get(GravityMoveState).pending.pop(entity_id, None)
        return
    world.resources.get(GravityMoveState).pending[entity_id] = GravityMove(
        action, remaining_action_steps
    )
    world.intents.emit(MoveIntent(entity_id, target, require_agent=True))


def _action_position(action: MoveAction, position: Position) -> Position:
    dx, dy = action_delta(action)
    return Position(position.x + dx, position.y + dy)


def _fall_position(world: World, position: Position) -> Position | None:
    target = Position(position.x, position.y + 1)
    return target if _can_move_to(world, target, include_bodies=True) else None


def _can_move_to(
    world: World,
    position: Position,
    *,
    include_bodies: bool,
) -> bool:
    return in_bounds(world.resources.get(GridConfig), position) and not _is_blocked_at(
        world, position, include_bodies=include_bodies
    )


def _is_blocked_at(
    world: World,
    position: Position,
    *,
    include_bodies: bool,
) -> bool:
    occupancy = world.resources.get(OccupancyIndex)
    return bool(occupancy.blockers_by_position.get(position)) or (
        include_bodies and bool(occupancy.bodies_by_position.get(position))
    )

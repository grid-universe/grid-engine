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
from grid_universe.plugins.movement_slippery.resources import (
    SlipperyMove,
    SlipperyMoveState,
)
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.queries import in_bounds
from grid_universe.plugins.position.resources import GridConfig


def start_slippery_movement_system(world: World) -> None:
    state = world.resources.get(SlipperyMoveState)
    state.pending.clear()

    context = world.resources.get(AgentAction)
    if not isinstance(context.action, MoveAction):
        return
    if world.resources.get(ActiveMovementRule).name != "slippery":
        return
    if world.resources.get(MoveBudget).count <= 0:
        return
    current = world.get(context.agent_id, Position)
    if current is None:
        return
    target = _next_slide_position(world, context.action, current)
    if target is None:
        return
    state.pending[context.agent_id] = SlipperyMove(context.action)
    world.intents.emit(MoveIntent(context.agent_id, target, require_agent=True))


def continue_slippery_movement_system(world: World) -> None:
    state = world.resources.get(SlipperyMoveState)

    for event in world.events.read(MoveSucceeded, "grid.movement_slippery.continue"):
        move = state.pending.get(event.entity_id)
        if move is None:
            continue
        target = _next_slide_position(world, move.action, event.to_position)
        if target is None:
            state.pending.pop(event.entity_id, None)
            continue
        world.intents.emit(MoveIntent(event.entity_id, target, require_agent=True))

    for blocked_event in world.events.read(
        MoveBlocked, "grid.movement_slippery.blocked"
    ):
        state.pending.pop(blocked_event.entity_id, None)


def _next_slide_position(
    world: World, action: MoveAction, position: Position
) -> Position | None:
    dx, dy = action_delta(action)
    target = Position(position.x + dx, position.y + dy)
    if not in_bounds(world.resources.get(GridConfig), target):
        return None
    if _is_blocked_at(world, target):
        return None
    return target


def _is_blocked_at(world: World, position: Position) -> bool:
    return bool(world.resources.get(OccupancyIndex).blockers_by_position.get(position))

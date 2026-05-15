from grid_universe.core.world import World
from grid_universe.plugins.agent.resources import AgentAction
from grid_universe.plugins.movement.actions import MoveAction, action_delta
from grid_universe.plugins.movement.events import MoveBlocked, MoveSucceeded
from grid_universe.plugins.movement.intents import MoveIntent
from grid_universe.plugins.movement.resources import (
    MoveBudget,
    ActiveMovementRule,
)
from grid_universe.plugins.movement_wraparound.resources import (
    WraparoundMove,
    WraparoundMoveState,
)
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.resources import GridConfig


def _wraparound_target(
    world: World, action: MoveAction, position: Position
) -> Position:
    dx, dy = action_delta(action)
    grid = world.resources.get(GridConfig)
    return Position((position.x + dx) % grid.width, (position.y + dy) % grid.height)


def start_wraparound_moves_system(world: World) -> None:
    state = world.resources.get(WraparoundMoveState)
    state.pending.clear()

    context = world.resources.get(AgentAction)
    if not isinstance(context.action, MoveAction):
        return
    if world.resources.get(ActiveMovementRule).name != "wraparound":
        return
    current = world.get(context.agent_id, Position)
    budget = world.resources.get(MoveBudget).count
    if current is None or budget <= 0:
        return

    target = _wraparound_target(world, context.action, current)
    if budget > 1:
        state.pending[context.agent_id] = WraparoundMove(context.action, budget - 1)
    world.intents.emit(MoveIntent(context.agent_id, target, require_agent=True))


def continue_wraparound_moves_system(world: World) -> None:
    state = world.resources.get(WraparoundMoveState)

    for event in world.events.read(
        MoveSucceeded, "grid.movement_wraparound.continue_moves"
    ):
        move = state.pending.pop(event.entity_id, None)
        if move is None:
            continue
        target = _wraparound_target(world, move.action, event.to_position)
        remaining_steps = move.remaining_steps - 1
        if remaining_steps > 0:
            state.pending[event.entity_id] = WraparoundMove(
                move.action, remaining_steps
            )
        world.intents.emit(MoveIntent(event.entity_id, target, require_agent=True))

    for blocked_event in world.events.read(
        MoveBlocked, "grid.movement_wraparound.blocked_moves"
    ):
        state.pending.pop(blocked_event.entity_id, None)

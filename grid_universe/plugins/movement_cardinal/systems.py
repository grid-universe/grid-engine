from grid_universe.core.world import World
from grid_universe.plugins.agent.resources import AgentAction
from grid_universe.plugins.movement.actions import MoveAction, action_delta
from grid_universe.plugins.movement.events import MoveBlocked, MoveSucceeded
from grid_universe.plugins.movement.intents import MoveIntent
from grid_universe.plugins.movement.resources import (
    MoveBudget,
    ActiveMovementRule,
)
from grid_universe.plugins.movement_cardinal.resources import (
    CardinalMove,
    CardinalMoveState,
)
from grid_universe.plugins.position.components import Position


def _cardinal_target(action: MoveAction, position: Position) -> Position:
    dx, dy = action_delta(action)
    return Position(position.x + dx, position.y + dy)


def start_cardinal_moves_system(world: World) -> None:
    state = world.resources.get(CardinalMoveState)
    state.pending.clear()

    context = world.resources.get(AgentAction)
    if not isinstance(context.action, MoveAction):
        return
    if world.resources.get(ActiveMovementRule).name != "cardinal":
        return
    current = world.get(context.agent_id, Position)
    budget = world.resources.get(MoveBudget).count
    if current is None or budget <= 0:
        return

    target = _cardinal_target(context.action, current)
    if budget > 1:
        state.pending[context.agent_id] = CardinalMove(context.action, budget - 1)
    world.intents.emit(MoveIntent(context.agent_id, target, require_agent=True))


def continue_cardinal_moves_system(world: World) -> None:
    state = world.resources.get(CardinalMoveState)

    for event in world.events.read(
        MoveSucceeded, "grid.movement_cardinal.continue_moves"
    ):
        move = state.pending.pop(event.entity_id, None)
        if move is None:
            continue
        target = _cardinal_target(move.action, event.to_position)
        remaining_steps = move.remaining_steps - 1
        if remaining_steps > 0:
            state.pending[event.entity_id] = CardinalMove(move.action, remaining_steps)
        world.intents.emit(MoveIntent(event.entity_id, target, require_agent=True))

    for blocked_event in world.events.read(
        MoveBlocked, "grid.movement_cardinal.blocked_moves"
    ):
        state.pending.pop(blocked_event.entity_id, None)

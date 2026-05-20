from grid_engine.core.world import World
from grid_engine.plugins.agent.resources import AgentAction
from grid_engine.plugins.movement.actions import MoveAction, action_delta
from grid_engine.plugins.movement.ops import cancel_move_continuations
from grid_engine.plugins.movement.messages import MoveBlocked, MoveSucceeded
from grid_engine.plugins.movement.intents import MoveIntent
from grid_engine.plugins.movement.resources import (
    MoveBudget,
)
from grid_engine.plugins.movement_slippery.resources import (
    SlipperyMove,
    SlipperyMoveState,
)
from grid_engine.plugins.position.components import Position
from grid_engine.plugins.position.queries import in_bounds
from grid_engine.plugins.position.resources import GridConfig

CONTINUE_SLIPPERY_MOVES_READER = "grid.movement_slippery.continue_moves"
BLOCKED_SLIPPERY_MOVES_READER = "grid.movement_slippery.blocked_moves"


def start_slippery_moves_system(world: World) -> None:
    state = world.resources.get(SlipperyMoveState)
    state.pending.clear()

    context = world.resources.get(AgentAction)
    if not isinstance(context.action, MoveAction):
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


def continue_slippery_moves_system(world: World) -> None:
    state = world.resources.get(SlipperyMoveState)
    if cancel_move_continuations(world, state.pending):
        return

    for message in world.messages.read(MoveSucceeded, CONTINUE_SLIPPERY_MOVES_READER):
        move = state.pending.get(message.entity_id)
        if move is None:
            continue
        target = _next_slide_position(world, move.action, message.to_position)
        if target is None:
            state.pending.pop(message.entity_id, None)
            continue
        world.intents.emit(MoveIntent(message.entity_id, target, require_agent=True))

    for blocked_message in world.messages.read(
        MoveBlocked, BLOCKED_SLIPPERY_MOVES_READER
    ):
        state.pending.pop(blocked_message.entity_id, None)


def _next_slide_position(
    world: World, action: MoveAction, position: Position
) -> Position | None:
    dx, dy = action_delta(action)
    target = Position(position.x + dx, position.y + dy)
    if not in_bounds(world.resources.get(GridConfig), target):
        return None
    return target

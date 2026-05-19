from __future__ import annotations

from collections.abc import Callable, MutableMapping
from typing import Any, Protocol, TypeVar

from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.plugins.agent.resources import AgentAction
from grid_universe.plugins.movement.actions import MoveAction
from grid_universe.plugins.movement.messages import MoveBlocked, MoveSucceeded
from grid_universe.plugins.movement.intents import (
    CancelMoveContinuationIntent,
    MoveIntent,
)
from grid_universe.plugins.movement.resources import MoveBudget
from grid_universe.plugins.position.components import Position


class StepMove(Protocol):
    @property
    def action(self) -> MoveAction: ...

    @property
    def remaining_steps(self) -> int: ...


MoveT = TypeVar("MoveT", bound=StepMove)


class StepMoveState(Protocol[MoveT]):
    pending: dict[EntityID, MoveT]


StepTarget = Callable[[World, MoveAction, Position], Position]
StepMoveFactory = Callable[[MoveAction, int], MoveT]


def cancel_move_continuations(
    world: World, pending: MutableMapping[EntityID, Any]
) -> bool:
    if not world.intents.drain(CancelMoveContinuationIntent):
        return False
    pending.clear()
    return True


def start_step_moves(
    world: World,
    state_type: type[StepMoveState[MoveT]],
    make_move: StepMoveFactory[MoveT],
    target: StepTarget,
) -> None:
    state = world.resources.get(state_type)
    state.pending.clear()

    context = world.resources.get(AgentAction)
    if not isinstance(context.action, MoveAction):
        return
    current = world.get(context.agent_id, Position)
    budget = world.resources.get(MoveBudget).count
    if current is None or budget <= 0:
        return

    if budget > 1:
        state.pending[context.agent_id] = make_move(context.action, budget - 1)
    world.intents.emit(
        MoveIntent(
            context.agent_id,
            target(world, context.action, current),
            require_agent=True,
        )
    )


def continue_step_moves(
    world: World,
    state_type: type[StepMoveState[MoveT]],
    make_move: StepMoveFactory[MoveT],
    target: StepTarget,
    *,
    move_reader_id: str,
    blocked_reader_id: str,
) -> None:
    state = world.resources.get(state_type)
    if cancel_move_continuations(world, state.pending):
        return

    for message in world.messages.read(MoveSucceeded, move_reader_id):
        move = state.pending.pop(message.entity_id, None)
        if move is None:
            continue
        remaining_steps = move.remaining_steps - 1
        if remaining_steps > 0:
            state.pending[message.entity_id] = make_move(move.action, remaining_steps)
        world.intents.emit(
            MoveIntent(
                message.entity_id,
                target(world, move.action, message.to_position),
                require_agent=True,
            )
        )

    for blocked_message in world.messages.read(MoveBlocked, blocked_reader_id):
        state.pending.pop(blocked_message.entity_id, None)

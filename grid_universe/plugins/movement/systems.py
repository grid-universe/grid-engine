from grid_universe.core.world import World
from grid_universe.plugins.agent.components import Agent
from grid_universe.plugins.movement.events import MoveBlocked, MoveSucceeded
from grid_universe.plugins.movement.intents import (
    BlockMoveIntent,
    BypassMoveIntent,
    MoveIntent,
    OverrideMoveBudgetIntent,
)
from grid_universe.plugins.movement.resources import (
    ActiveMovementRule,
    MoveBlocks,
    MoveBudget,
    MoveBypasses,
)
from grid_universe.plugins.metadata.commands import (
    publish_world_state,
)
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.intents import SetPositionIntent
from grid_universe.plugins.position.queries import in_bounds
from grid_universe.plugins.position.resources import (
    GridConfig,
)


def reset_move_resources_system(world: World) -> None:
    world.resources.get(MoveBudget).count = 1
    world.resources.get(MoveBlocks).values.clear()
    world.resources.get(MoveBypasses).entity_ids.clear()


def has_pending_moves(world: World) -> bool:
    return bool(world.intents.get(MoveIntent))


def apply_move_budget_overrides_system(world: World) -> None:
    budget = world.resources.get(MoveBudget)
    for intent in world.intents.drain(OverrideMoveBudgetIntent):
        budget.count = intent.value


def apply_move_bypass_intents_system(world: World) -> None:
    bypasses = world.resources.get(MoveBypasses).entity_ids
    for intent in world.intents.drain(BypassMoveIntent):
        bypasses.add(intent.entity_id)


def apply_move_block_intents_system(world: World) -> None:
    blocks = world.resources.get(MoveBlocks).values
    for intent in world.intents.drain(BlockMoveIntent):
        blocks.add((intent.entity_id, intent.target_position))


def resolve_move_intents_system(world: World) -> None:
    for intent in world.intents.drain(MoveIntent):
        _resolve_move(world, intent)


def publish_state_system(world: World) -> None:
    publish_world_state(world, "movement", world.resources.get(ActiveMovementRule).name)


def _resolve_move(world: World, intent: MoveIntent) -> None:
    from_position = world.get(intent.entity_id, Position)
    if from_position is None:
        return
    if intent.require_agent and not world.has(intent.entity_id, Agent):
        return
    if not in_bounds(world.resources.get(GridConfig), intent.to_position):
        world.events.emit(
            MoveBlocked(intent.entity_id, from_position, intent.to_position)
        )
        return
    if _move_is_blocked(world, intent):
        world.events.emit(
            MoveBlocked(intent.entity_id, from_position, intent.to_position)
        )
        return
    world.intents.emit(SetPositionIntent(intent.entity_id, intent.to_position))
    world.events.emit(
        MoveSucceeded(intent.entity_id, from_position, intent.to_position)
    )


def _move_is_blocked(world: World, intent: MoveIntent) -> bool:
    return (intent.entity_id, intent.to_position) in world.resources.get(
        MoveBlocks
    ).values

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
    move_intents = world.intents.drain(MoveIntent)
    if not move_intents:
        return

    positions = world.components(Position)
    grid = world.resources.get(GridConfig)
    blocks = world.resources.get(MoveBlocks).values
    emit_event = world.events.emit
    emit_intent = world.intents.emit
    agents: dict[int, Agent] | None = None

    for intent in move_intents:
        from_position = positions.get(intent.entity_id)
        if from_position is None:
            continue
        if intent.require_agent:
            if agents is None:
                agents = world.components(Agent)
            if intent.entity_id not in agents:
                continue
        target = intent.to_position
        if not (0 <= target.x < grid.width and 0 <= target.y < grid.height):
            emit_event(MoveBlocked(intent.entity_id, from_position, target))
            continue
        if (intent.entity_id, target) in blocks:
            emit_event(MoveBlocked(intent.entity_id, from_position, target))
            continue
        emit_intent(SetPositionIntent(intent.entity_id, target))
        emit_event(MoveSucceeded(intent.entity_id, from_position, target))


def publish_state_system(world: World) -> None:
    publish_world_state(world, "movement", world.resources.get(ActiveMovementRule).name)

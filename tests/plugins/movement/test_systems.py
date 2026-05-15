from grid_universe.plugins.agent.components import Agent
from grid_universe.plugins.blocking.components import Blocking
from grid_universe.plugins.effect_phasing.components import Phasing
from grid_universe.plugins.movement.events import MoveBlocked, MoveSucceeded
from grid_universe.plugins.movement.intents import MoveIntent
from grid_universe.plugins.movement.intents import OverrideMoveBudgetIntent
from grid_universe.plugins.movement.resources import (
    MoveBlocks,
    MoveBudget,
    MoveBypasses,
)
from grid_universe.plugins.movement.systems import (
    apply_move_block_intents_system,
    apply_move_bypass_intents_system,
    apply_move_budget_overrides_system,
    has_pending_moves,
    reset_move_resources_system,
    resolve_move_intents_system,
)
from grid_universe.plugins.blocking.systems import block_move_intents_system
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.systems import apply_position_intents_system
from grid_universe.plugins.status.components import Status
from grid_universe.plugins.effect_phasing.systems import phase_move_intents_system
from tests.plugins.helpers import add_entity, make_world


def test_reset_move_resources_system_resets_move_resources() -> None:
    world = make_world()
    world.resources.get(MoveBudget).count = 4
    world.resources.get(MoveBlocks).values.add((1, Position(1, 1)))
    world.resources.get(MoveBypasses).entity_ids.add(1)

    reset_move_resources_system(world)

    assert world.resources.get(MoveBudget).count == 1
    assert world.resources.get(MoveBlocks).values == set()
    assert world.resources.get(MoveBypasses).entity_ids == set()


def test_has_pending_moves_tracks_move_intents() -> None:
    world = make_world()

    assert not has_pending_moves(world)

    world.intents.emit(MoveIntent(1, Position(1, 0)))

    assert has_pending_moves(world)


def test_apply_move_budget_overrides_system_uses_last_override() -> None:
    world = make_world()
    world.intents.emit(OverrideMoveBudgetIntent(value=3))
    world.intents.emit(OverrideMoveBudgetIntent(value=2))

    apply_move_budget_overrides_system(world)

    assert world.resources.get(MoveBudget).count == 2
    assert world.intents.get(OverrideMoveBudgetIntent) == []


def test_resolve_move_intents_moves_entities_and_emits_events() -> None:
    world = make_world()
    entity_id = add_entity(world, Position(1, 1))
    world.intents.emit(MoveIntent(entity_id, Position(2, 1)))

    resolve_move_intents_system(world)
    apply_position_intents_system(world)

    assert world.get(entity_id, Position) == Position(2, 1)
    assert world.events.get(MoveSucceeded) == [
        MoveSucceeded(entity_id, Position(1, 1), Position(2, 1))
    ]


def test_resolve_move_intents_ignores_entities_without_position() -> None:
    world = make_world()
    entity_id = add_entity(world, None)
    world.intents.emit(MoveIntent(entity_id, Position(1, 0)))

    resolve_move_intents_system(world)

    assert world.events.get(MoveSucceeded) == []
    assert world.events.get(MoveBlocked) == []


def test_resolve_move_intents_blocks_out_of_bounds_moves() -> None:
    world = make_world(width=2, height=2)
    entity_id = add_entity(world, Position(0, 0))
    world.intents.emit(MoveIntent(entity_id, Position(-1, 0)))

    resolve_move_intents_system(world)

    assert world.get(entity_id, Position) == Position(0, 0)
    assert world.events.get(MoveBlocked) == [
        MoveBlocked(entity_id, Position(0, 0), Position(-1, 0))
    ]


def test_resolve_move_intents_honors_blocking_plugin_marks() -> None:
    world = make_world()
    entity_id = add_entity(world, Position(0, 0))
    add_entity(world, Position(1, 0), Blocking())
    world.intents.emit(MoveIntent(entity_id, Position(1, 0)))

    block_move_intents_system(world)
    apply_move_block_intents_system(world)
    resolve_move_intents_system(world)

    assert world.get(entity_id, Position) == Position(0, 0)
    assert world.events.get(MoveBlocked) == [
        MoveBlocked(entity_id, Position(0, 0), Position(1, 0))
    ]


def test_resolve_move_intents_can_require_agent_component() -> None:
    world = make_world()
    entity_id = add_entity(world, Position(0, 0))
    world.intents.emit(MoveIntent(entity_id, Position(1, 0), require_agent=True))

    resolve_move_intents_system(world)

    assert world.get(entity_id, Position) == Position(0, 0)

    world.add_component(entity_id, Agent())
    world.intents.emit(MoveIntent(entity_id, Position(1, 0), require_agent=True))
    resolve_move_intents_system(world)
    apply_position_intents_system(world)

    assert world.get(entity_id, Position) == Position(1, 0)


def test_resolve_move_intents_uses_phasing_to_bypass_blocking() -> None:
    world = make_world()
    entity_id = add_entity(world, Position(0, 0))
    effect_id = add_entity(world, None, Phasing())
    world.add_component(entity_id, Status({effect_id}))
    add_entity(world, Position(1, 0), Blocking())
    world.intents.emit(MoveIntent(entity_id, Position(1, 0)))

    phase_move_intents_system(world)
    apply_move_bypass_intents_system(world)
    block_move_intents_system(world)
    apply_move_block_intents_system(world)
    resolve_move_intents_system(world)
    apply_position_intents_system(world)

    assert world.get(entity_id, Position) == Position(1, 0)
    assert world.events.get(MoveSucceeded) == [
        MoveSucceeded(entity_id, Position(0, 0), Position(1, 0))
    ]

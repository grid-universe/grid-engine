from grid_universe.plugins.ai_patrol.components import Patrol
from grid_universe.plugins.ai_patrol.systems import patrol_bounce_system, patrol_system
from grid_universe.plugins.blocking.components import Blocking
from grid_universe.plugins.blocking.systems import block_move_intents_system
from grid_universe.plugins.movement.intents import MoveIntent
from grid_universe.plugins.movement.systems import (
    apply_move_block_intents_system,
    resolve_move_intents_system,
)
from grid_universe.plugins.overlap.components import Body
from grid_universe.plugins.position.components import Position
from tests.plugins.helpers import add_entity, make_world


def test_patrol_system_emits_move_intent_for_autonomous_entity() -> None:
    world = make_world(width=4, height=1)
    entity_id = add_entity(world, Position(1, 0), Patrol("right"))

    patrol_system(world)

    assert world.intents.get(MoveIntent) == [MoveIntent(entity_id, Position(2, 0))]


def test_patrol_system_reverses_mover_when_blocked() -> None:
    world = make_world(width=4, height=1)
    entity_id = add_entity(
        world,
        Position(1, 0),
        Patrol("right"),
        Blocking(),
    )
    add_entity(world, Position(2, 0), Body())

    patrol_system(world)
    block_move_intents_system(world)
    apply_move_block_intents_system(world)
    resolve_move_intents_system(world)
    patrol_bounce_system(world)

    assert world.get(entity_id, Patrol) == Patrol("left")


def test_patrol_system_reverses_mover_at_grid_boundary() -> None:
    world = make_world(width=2, height=1)
    entity_id = add_entity(world, Position(1, 0), Patrol("right"))

    patrol_system(world)
    resolve_move_intents_system(world)
    patrol_bounce_system(world)

    assert world.get(entity_id, Patrol) == Patrol("left")


def test_patrol_system_allows_non_blocking_body_overlap() -> None:
    world = make_world(width=4, height=1)
    entity_id = add_entity(
        world,
        Position(1, 0),
        Patrol("right"),
        Body(),
    )
    add_entity(world, Position(2, 0), Body())

    patrol_system(world)

    assert world.get(entity_id, Patrol) == Patrol("right")
    assert world.intents.get(MoveIntent) == [MoveIntent(entity_id, Position(2, 0))]

from grid_universe.plugins.lifecycle.intents import RemoveEntityIntent
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.events import PositionChanged
from grid_universe.plugins.position.intents import (
    RemovePositionIntent,
    SetPositionIntent,
)
from grid_universe.plugins.position.resources import PositionHistory
from grid_universe.plugins.position.resources import PositionIndex
from grid_universe.plugins.position.systems import (
    apply_position_intents_system,
    prepare_position_system,
    remove_positions_for_removed_entities_system,
    snapshot_position_system,
)
from tests.plugins.helpers import add_entity, make_world


def test_prepare_position_system_rebuilds_index_and_snapshots_positions() -> None:
    world = make_world()
    entity_id = add_entity(world, Position(1, 1))

    prepare_position_system(world)

    assert world.resources.get(PositionHistory).previous == {entity_id: Position(1, 1)}


def test_snapshot_position_system_updates_previous_positions() -> None:
    world = make_world()
    entity_id = add_entity(world, Position(1, 1))
    world.components(Position)[entity_id] = Position(2, 1)

    snapshot_position_system(world)

    assert world.resources.get(PositionHistory).previous == {entity_id: Position(2, 1)}


def test_apply_position_intents_system_sets_positions_and_emits_events() -> None:
    world = make_world()
    entity_id = add_entity(world, Position(1, 1))
    world.intents.emit(SetPositionIntent(entity_id, Position(2, 1)))

    apply_position_intents_system(world)

    assert world.get(entity_id, Position) == Position(2, 1)
    assert world.events.get(PositionChanged) == [
        PositionChanged(entity_id, Position(1, 1), Position(2, 1))
    ]


def test_apply_position_intents_system_ignores_noop_and_adds_new_positions() -> None:
    world = make_world()
    entity_id = add_entity(world, Position(1, 1))
    world.intents.emit(SetPositionIntent(entity_id, Position(1, 1)))

    apply_position_intents_system(world)

    assert world.events.get(PositionChanged) == []
    assert world.resources.get(PositionIndex).index == {Position(1, 1): [entity_id]}

    new_entity_id = add_entity(world, None)
    world.intents.emit(SetPositionIntent(new_entity_id, Position(2, 1)))

    apply_position_intents_system(world)

    assert world.get(new_entity_id, Position) == Position(2, 1)
    assert world.events.get(PositionChanged) == []


def test_apply_position_intents_system_removes_positions_and_emits_events() -> None:
    world = make_world()
    entity_id = add_entity(world, Position(1, 1))
    world.intents.emit(RemovePositionIntent(entity_id))

    apply_position_intents_system(world)

    assert world.get(entity_id, Position) is None


def test_remove_positions_for_removed_entities_system_observes_lifecycle_intents() -> (
    None
):
    world = make_world()
    entity_id = add_entity(world, Position(1, 1))
    world.intents.emit(RemoveEntityIntent(entity_id))

    remove_positions_for_removed_entities_system(world)

    assert world.get(entity_id, Position) is None
    assert world.intents.get(RemoveEntityIntent) == [RemoveEntityIntent(entity_id)]


def test_apply_position_intents_system_handles_stale_index_buckets() -> None:
    world = make_world()
    entity_id = add_entity(world, Position(1, 1))
    world.resources.get(PositionIndex).index = {}
    world.intents.emit(SetPositionIntent(entity_id, Position(2, 1)))

    apply_position_intents_system(world)

    assert world.get(entity_id, Position) == Position(2, 1)

    world.resources.get(PositionIndex).index = {Position(2, 1): []}
    world.intents.emit(RemovePositionIntent(entity_id))

    apply_position_intents_system(world)

    assert world.get(entity_id, Position) is None

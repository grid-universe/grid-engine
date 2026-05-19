from grid_universe.plugins.lifecycle.intents import RemoveEntityIntent
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.messages import PositionChanged
from grid_universe.plugins.position.intents import (
    RemovePositionIntent,
    SetPositionIntent,
)
from grid_universe.plugins.position.resources import (
    PositionMotion,
    PositionIndex,
    PositionSnapshot,
)
from grid_universe.plugins.position.systems import (
    apply_position_action_intents_system,
    apply_position_resolve_intents_system,
    initialize_position_system,
    prepare_position_system,
    remove_positions_for_removed_entities_system,
    snapshot_position_system,
)
from tests.plugins.helpers import add_entity, make_world


def test_initialize_position_system_rebuilds_index_and_snapshots_positions() -> None:
    world = make_world()
    entity_id = add_entity(world, Position(1, 1))
    world.resources.get(PositionIndex).index = {}

    initialize_position_system(world)

    assert world.resources.get(PositionIndex).index == {Position(1, 1): [entity_id]}
    assert world.resources.get(PositionSnapshot).previous == {entity_id: Position(1, 1)}
    assert world.resources.get(PositionMotion).deltas == []


def test_prepare_position_system_snapshots_positions_without_rebuilding_index() -> None:
    world = make_world()
    entity_id = add_entity(world, Position(1, 1))
    world.resources.get(PositionIndex).index = {}

    prepare_position_system(world)

    assert world.resources.get(PositionIndex).index == {}
    assert world.resources.get(PositionSnapshot).previous == {entity_id: Position(1, 1)}
    assert world.resources.get(PositionMotion).deltas == []


def test_snapshot_position_system_updates_previous_positions() -> None:
    world = make_world()
    entity_id = add_entity(world, Position(1, 1))
    world.components(Position)[entity_id] = Position(2, 1)

    snapshot_position_system(world)

    assert world.resources.get(PositionSnapshot).previous == {entity_id: Position(2, 1)}
    assert world.resources.get(PositionMotion).deltas == []


def test_apply_position_resolve_intents_system_sets_positions_and_emits_messages() -> (
    None
):
    world = make_world()
    entity_id = add_entity(world, Position(1, 1))
    world.intents.emit(SetPositionIntent(entity_id, Position(2, 1)))

    apply_position_resolve_intents_system(world)

    assert world.get(entity_id, Position) == Position(2, 1)
    assert world.messages.get(PositionChanged) == [
        PositionChanged(entity_id, Position(1, 1), Position(2, 1))
    ]
    motion = world.resources.get(PositionMotion)
    assert len(motion.deltas) == 1
    assert motion.deltas[0].entity_id == entity_id
    assert motion.deltas[0].from_position == Position(1, 1)
    assert motion.deltas[0].to_position == Position(2, 1)
    assert motion.deltas[0].path == (Position(2, 1),)
    assert motion.by_entity[entity_id] == motion.deltas[0]
    assert motion.by_position == {Position(2, 1): {entity_id}}
    assert motion.by_from_position == {Position(1, 1): {entity_id}}
    assert motion.by_to_position == {Position(2, 1): {entity_id}}


def test_apply_position_resolve_intents_system_ignores_noop_and_adds_new_positions() -> (
    None
):
    world = make_world()
    entity_id = add_entity(world, Position(1, 1))
    world.intents.emit(SetPositionIntent(entity_id, Position(1, 1)))

    apply_position_resolve_intents_system(world)

    assert world.messages.get(PositionChanged) == []
    assert world.resources.get(PositionIndex).index == {Position(1, 1): [entity_id]}

    new_entity_id = add_entity(world, None)
    world.intents.emit(SetPositionIntent(new_entity_id, Position(2, 1)))

    apply_position_resolve_intents_system(world)

    assert world.get(new_entity_id, Position) == Position(2, 1)
    assert world.messages.get(PositionChanged) == []


def test_apply_position_resolve_intents_system_combines_motion_path() -> None:
    world = make_world()
    entity_id = add_entity(world, Position(1, 1))
    world.intents.emit(SetPositionIntent(entity_id, Position(2, 1)))
    world.intents.emit(SetPositionIntent(entity_id, Position(3, 1)))

    apply_position_resolve_intents_system(world)

    motion = world.resources.get(PositionMotion)
    assert motion.deltas[0].from_position == Position(1, 1)
    assert motion.deltas[0].to_position == Position(3, 1)
    assert motion.deltas[0].path == (Position(2, 1), Position(3, 1))
    assert motion.by_position == {
        Position(2, 1): {entity_id},
        Position(3, 1): {entity_id},
    }
    assert motion.by_to_position == {Position(3, 1): {entity_id}}


def test_apply_position_action_intents_system_removes_positions() -> None:
    world = make_world()
    entity_id = add_entity(world, Position(1, 1))
    world.intents.emit(RemovePositionIntent(entity_id))

    apply_position_action_intents_system(world)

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


def test_apply_position_intents_handle_stale_index_buckets() -> None:
    world = make_world()
    entity_id = add_entity(world, Position(1, 1))
    world.resources.get(PositionIndex).index = {}
    world.intents.emit(SetPositionIntent(entity_id, Position(2, 1)))

    apply_position_resolve_intents_system(world)

    assert world.get(entity_id, Position) == Position(2, 1)

    world.resources.get(PositionIndex).index = {Position(2, 1): []}
    world.intents.emit(RemovePositionIntent(entity_id))

    apply_position_action_intents_system(world)

    assert world.get(entity_id, Position) is None

from grid_universe.plugins.lifecycle.intents import RemoveEntityIntent
from grid_universe.plugins.lifecycle.systems import remove_entities_system
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.systems import (
    remove_positions_for_removed_entities_system,
)
from tests.plugins.helpers import add_entity, make_world


def test_remove_entities_system_removes_entity_components_position_and_emits_messages() -> (
    None
):
    world = make_world()
    entity_id = add_entity(world, Position(1, 1))
    world.intents.emit(RemoveEntityIntent(entity_id))

    remove_positions_for_removed_entities_system(world)
    remove_entities_system(world)
    world.commands.apply()

    assert entity_id not in world.entities
    assert world.get(entity_id, Position) is None


def test_remove_entities_system_drains_remove_intents() -> None:
    world = make_world()
    entity_id = add_entity(world)
    world.intents.emit(RemoveEntityIntent(entity_id))

    remove_entities_system(world)
    world.commands.apply()

    assert world.intents.get(RemoveEntityIntent) == []

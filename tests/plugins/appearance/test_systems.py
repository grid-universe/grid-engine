from grid_engine.core.world import World
from grid_engine.plugins.appearance.components import DirectionIndicator
from grid_engine.plugins.appearance.systems import update_direction_indicators_system
from grid_engine.plugins.movement.messages import MoveSucceeded
from grid_engine.plugins.position.components import Position


def test_update_direction_indicators_uses_latest_move_messages() -> None:
    world = World()
    entity_id = world.create_entity()
    world.messages.emit(MoveSucceeded(entity_id, Position(0, 0), Position(1, 0)))
    world.messages.emit(MoveSucceeded(entity_id, Position(1, 0), Position(2, 0)))

    update_direction_indicators_system(world)

    assert world.get(entity_id, DirectionIndicator) == DirectionIndicator(
        direction=(1, 0),
        count=2,
    )


def test_update_direction_indicators_replaces_stale_indicators() -> None:
    world = World()
    entity_id = world.create_entity()
    world.add_component(entity_id, DirectionIndicator(direction=(1, 0), count=3))

    update_direction_indicators_system(world)

    assert world.components(DirectionIndicator) == {}

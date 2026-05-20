from grid_universe.core.world import World
from grid_universe.examples.gameplay_worlds import build_basic_movement
from grid_universe.core.app import App
from grid_universe.plugins.metadata.ops import (
    publish_entity_state,
    publish_world_state,
)
from grid_universe.plugins.metadata.components import EntityRef
from grid_universe.plugins.metadata.resources import WorldPublishedState
from grid_universe.plugins.observation_grid.resources import GridObservation
from grid_universe.plugins.observation_grid.systems import build_grid_observation_system
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.resources import GridConfig
from grid_universe.builder import AppBuilder, movement, objectives, observation


def _environment_app() -> App:
    return (
        AppBuilder()
        .use(movement("cardinal"), objectives("exit"), observation("grid"))
        .build()
    )


def test_build_grid_observation_system_writes_grid_observation() -> None:
    world = build_basic_movement()
    _environment_app().reset(world)
    world.resources.add(GridObservation())

    build_grid_observation_system(world)

    observation = world.resources.get(GridObservation)
    assert observation.width == 7
    assert observation.height == 5
    assert observation.world["movement"] == "cardinal"
    assert observation.world["phase"] == "ongoing"
    assert any(
        entity.get("agent") is True
        for column in observation.grid
        for cell in column
        for entity in cell
    )


def test_build_grid_observation_system_expands_entity_refs() -> None:
    world = World()
    world.resources.add(GridConfig(width=2, height=1))
    world.resources.add(WorldPublishedState())
    world.resources.add(GridObservation())
    item_id = world.create_entity()
    effect_id = world.create_entity()
    world.add_component(item_id, Position(0, 0))
    publish_entity_state(world, item_id, "effect", EntityRef(effect_id))
    publish_entity_state(world, effect_id, "effect_type", "PHASING")
    publish_world_state(world, "selected", EntityRef(effect_id))

    build_grid_observation_system(world)

    observation = world.resources.get(GridObservation)
    assert observation.world["selected"] == {
        "id": effect_id,
        "effect_type": "PHASING",
    }
    assert observation.grid[0][0] == (
        {
            "id": item_id,
            "effect": {"id": effect_id, "effect_type": "PHASING"},
        },
    )

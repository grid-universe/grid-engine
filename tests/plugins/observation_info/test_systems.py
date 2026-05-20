from grid_universe.core.app import App
from grid_universe.env import Action, to_plugin_action
from grid_universe.examples.gameplay_worlds import build_basic_movement
from grid_universe.plugins.agent.components import Agent
from grid_universe.plugins.agent.resources import AgentAction
from grid_universe.plugins.metadata.ops import publish_entity_state
from grid_universe.plugins.metadata.components import EntityRef, EntityRefs
from grid_universe.plugins.observation_info.resources import ObservationInfo
from grid_universe.plugins.observation_info.systems import build_observation_info_system
from grid_universe.builder import (
    AppBuilder,
    damage,
    movement,
    objectives,
    observation,
    score,
)


def _environment_app() -> App:
    return (
        AppBuilder()
        .use(
            movement("cardinal"),
            objectives("exit"),
            score(),
            damage(),
            observation("image"),
        )
        .build()
    )


def test_build_observation_info_system_snapshots_published_state() -> None:
    world = build_basic_movement()
    _environment_app().reset(world)
    agent_id = next(iter(world.components(Agent)))
    world.resources.add(ObservationInfo())

    build_observation_info_system(world)

    info = world.resources.get(ObservationInfo)

    assert info.entities[agent_id]["health_current"] == 5
    assert info.entities[agent_id]["health_max"] == 5
    assert info.world["score"] == 0
    assert info.world["phase"] == "ongoing"
    assert info.world["turn"] == 0
    assert info.world["movement"] == "cardinal"


def test_build_observation_info_system_expands_entity_refs() -> None:
    world = build_basic_movement()
    _environment_app().reset(world)
    agent_id = next(iter(world.components(Agent)))
    item_id = world.create_entity()
    effect_id = world.create_entity()
    publish_entity_state(world, item_id, "item_type", "key")
    publish_entity_state(world, item_id, "key_id", "blue")
    publish_entity_state(world, effect_id, "effect_type", "speed_boost")
    publish_entity_state(world, agent_id, "target", EntityRef(item_id))
    publish_entity_state(world, agent_id, "inventory", EntityRefs((item_id,)))
    publish_entity_state(world, agent_id, "effects", EntityRefs((effect_id,)))
    world.resources.add(ObservationInfo())

    build_observation_info_system(world)

    info = world.resources.get(ObservationInfo)
    assert info.entities[agent_id]["target"] == {
        "id": item_id,
        "item_type": "key",
        "key_id": "blue",
    }
    assert info.entities[agent_id]["inventory"] == (
        {"id": item_id, "item_type": "key", "key_id": "blue"},
    )
    assert info.entities[agent_id]["effects"] == (
        {"id": effect_id, "effect_type": "speed_boost"},
    )


def test_build_observation_info_system_breaks_reference_cycles() -> None:
    world = build_basic_movement()
    _environment_app().reset(world)
    first_id = world.create_entity()
    second_id = world.create_entity()
    publish_entity_state(world, first_id, "next", EntityRef(second_id))
    publish_entity_state(world, second_id, "next", EntityRef(first_id))
    world.resources.add(ObservationInfo())

    build_observation_info_system(world)

    info = world.resources.get(ObservationInfo)
    assert info.entities[first_id] == {
        "id": first_id,
        "next": {"id": second_id, "next": {"id": first_id}},
    }


def test_build_observation_info_system_reflects_runtime_changes() -> None:
    world = build_basic_movement()
    agent_id = next(iter(world.components(Agent)))
    app = _environment_app()
    app.reset(world)

    world.resources.set(
        AgentAction, AgentAction(to_plugin_action(Action.RIGHT), agent_id)
    )
    app.step(world)
    world.resources.add(ObservationInfo())

    build_observation_info_system(world)

    assert world.resources.get(ObservationInfo).world["turn"] == 1

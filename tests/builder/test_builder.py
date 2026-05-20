import pytest

from grid_universe.builder import WorldBuilder
from grid_universe.plugins.agent.components import Agent
from grid_universe.plugins.ai_path_chase.components import PathChase
from grid_universe.plugins.clock.resources import Clock
from grid_universe.plugins.doorkey.components import Key
from grid_universe.plugins.effect.components import Status, TimeLimit
from grid_universe.plugins.effect_phasing.components import GrantsPhasing
from grid_universe.plugins.inventory.components import Inventory
from grid_universe.plugins.portal.components import Portal
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.score.resources import Score, StepCost
from grid_universe.plugins.terminal.resources import TerminalState


def test_builder_allocates_entity_ids() -> None:
    builder = WorldBuilder(2, 1)

    agent = builder.add((0, 0), Agent()).last_entity_id
    world = builder.build()

    assert agent == 1
    assert world.get(agent, Agent) == Agent()
    assert world.get(agent, Position) == Position(0, 0)


def test_builder_add_methods_are_fluent() -> None:
    world = WorldBuilder(2, 1).add_agent((0, 0)).add_exit((1, 0)).build()

    assert world.get(1, Agent) == Agent()
    assert world.get(1, Position) == Position(0, 0)


def test_builder_preserves_explicit_entity_ids() -> None:
    builder = WorldBuilder(2, 1)

    explicit = builder.add((0, 0), Agent(), entity_id=7).last_entity_id
    automatic = builder.add((1, 0)).last_entity_id
    world = builder.build()

    assert explicit == 7
    assert automatic == 8
    assert world.get(7, Position) == Position(0, 0)
    assert world.get(8, Position) == Position(1, 0)


def test_builder_rejects_duplicate_entity_ids() -> None:
    builder = WorldBuilder(2, 1)

    builder.add((0, 0), entity_id=3)

    with pytest.raises(ValueError, match="EntityID 3 already exists"):
        builder.add((1, 0), entity_id=3)


def test_builder_rejects_unknown_relationship_ids() -> None:
    builder = WorldBuilder(2, 1)

    with pytest.raises(ValueError, match="Inventory item EntityID\\(s\\)"):
        builder.add_agent((0, 0), inventory=[99])

    with pytest.raises(ValueError, match="Path chase target EntityID\\(s\\)"):
        builder.add_monster((0, 0), path_chase=99)

    with pytest.raises(ValueError, match="Portal pair EntityID\\(s\\)"):
        builder.add_portal((0, 0), pair=99)


def test_builder_rejects_non_portal_pairs() -> None:
    builder = WorldBuilder(2, 1)

    entity_id = builder.add((0, 0)).last_entity_id

    with pytest.raises(ValueError, match="is not a portal"):
        builder.add_portal((1, 0), pair=entity_id)


def test_builder_links_inventory_and_status_ids_directly() -> None:
    builder = WorldBuilder(1, 1)

    key = builder.add_key(None, "red").last_entity_id
    phasing = builder.add(None, GrantsPhasing(), TimeLimit(3)).last_entity_id
    agent = builder.add_agent((0, 0), inventory=[key], status=[phasing]).last_entity_id
    world = builder.build()

    assert world.get(agent, Inventory) == Inventory({key})
    assert world.get(agent, Status) == Status({phasing})
    assert world.get(key, Key) == Key("red")


def test_builder_wires_relationships() -> None:
    builder = WorldBuilder(7, 5)

    agent = builder.add_agent((1, 1)).last_entity_id
    monster = builder.add_monster((6, 1), damage=2, path_chase=agent).last_entity_id
    first_portal = builder.add_portal((0, 0)).last_entity_id
    second_portal = builder.add_portal((6, 4), pair=first_portal).last_entity_id
    world = builder.build()

    assert world.get(monster, PathChase) == PathChase(target=agent)
    assert world.get(first_portal, Portal) == Portal(pair_entity=second_portal)
    assert world.get(second_portal, Portal) == Portal(pair_entity=first_portal)


def test_builder_init_only_sets_grid_resources() -> None:
    builder = WorldBuilder(7, 5)
    world = builder.build()

    assert not world.resources.has(StepCost)
    assert not world.resources.has(Score)
    assert not world.resources.has(Clock)
    assert not world.resources.has(TerminalState)


def test_builder_fluent_options_set_world_resources() -> None:
    builder = (
        WorldBuilder(7, 5)
        .with_seed(123)
        .with_step_cost(7)
        .with_turn(4)
        .with_score(11)
        .with_turn_limit(20)
        .with_terminal(message="ready")
    )
    world = builder.build()

    assert world.resources.get(StepCost).amount == 7
    assert world.resources.get(Score).value == 11
    assert world.resources.get(Clock).turn == 4
    assert world.resources.get(Clock).turn_limit == 20
    assert world.resources.get(TerminalState).message == "ready"

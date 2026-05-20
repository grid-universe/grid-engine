import pytest

from grid_universe.env import Action
from grid_universe.plugins.damage.components import Damage, Dead, Health
from grid_universe.plugins.overlap.components import Body

from tests.integration.helpers import (
    grid,
    health_of,
    position_of,
    step_agent,
    terminal_state,
    world_from,
)


def test_contact_damage_reduces_health_and_accumulates_multiple_sources() -> None:
    builder = grid(3, 1)
    agent = builder.add_agent((0, 0), health=10).last_entity_id
    builder.add_hazard((1, 0), "spikes", damage=3)
    builder.add_hazard((1, 0), "monster", damage=4)

    world = step_agent(world_from(builder), agent, Action.RIGHT)

    assert position_of(world, agent) == (1, 0)
    assert health_of(world, agent) == 3
    assert not world.has(agent, Dead)


def test_damage_is_clamped_at_zero_and_marks_entity_dead() -> None:
    builder = grid(3, 1)
    agent = builder.add_agent((0, 0), health=6).last_entity_id
    builder.add_hazard((1, 0), "lava", damage=10)

    world = step_agent(world_from(builder), agent, Action.RIGHT)

    assert health_of(world, agent) == 0
    assert world.has(agent, Dead)
    assert terminal_state(world).lose


def test_lethal_damage_sets_health_to_zero_even_without_damage_amount() -> None:
    builder = grid(3, 1)
    agent = builder.add_agent((0, 0), health=10).last_entity_id
    builder.add_hazard((1, 0), "lava", damage=0, lethal=True)

    world = step_agent(world_from(builder), agent, Action.RIGHT)

    assert health_of(world, agent) == 0
    assert world.has(agent, Dead)
    assert terminal_state(world).lose


def test_zero_damage_has_no_effect_and_negative_damage_raises() -> None:
    builder = grid(3, 1)
    agent = builder.add_agent((0, 0), health=5).last_entity_id
    builder.add_hazard((1, 0), "mist", damage=0)

    world = step_agent(world_from(builder), agent, Action.RIGHT)

    assert health_of(world, agent) == 5
    assert not world.has(agent, Dead)

    builder = grid(3, 1)
    agent = builder.add_agent((0, 0), health=5).last_entity_id
    builder.add((1, 0), Body(), Damage(-1))

    with pytest.raises(ValueError, match="negative damage"):
        step_agent(world_from(builder), agent, Action.RIGHT)


def test_immunity_blocks_damage_once_then_expires() -> None:
    builder = grid(3, 1)
    agent = builder.add_agent((0, 0), health=5).last_entity_id
    builder.add_immunity((0, 0), usage=1)
    builder.add_hazard((1, 0), "spikes", damage=2)

    world = world_from(builder)
    world = step_agent(world, agent, Action.PICK_UP)
    world = step_agent(world, agent, Action.RIGHT)

    assert health_of(world, agent) == 5

    world = step_agent(world, agent, Action.WAIT)

    assert health_of(world, agent) == 3


def test_no_damage_when_not_in_contact_or_without_health() -> None:
    builder = grid(3, 1)
    agent = builder.add_agent((0, 0), health=7).last_entity_id
    builder.add_hazard((2, 0), "spikes", damage=5)

    world = step_agent(world_from(builder), agent, Action.WAIT)

    assert health_of(world, agent) == 7

    builder = grid(3, 1)
    agent = builder.add_agent((0, 0), health=None).last_entity_id
    builder.add_hazard((0, 0), "spikes", damage=5)

    world = step_agent(world_from(builder), agent, Action.WAIT)

    assert world.get(agent, Health) is None


def test_multiple_agents_take_damage_at_their_own_positions_each_step() -> None:
    builder = grid(3, 3)
    first_agent = builder.add_agent((0, 0), health=7).last_entity_id
    second_agent = builder.add_agent((1, 1), health=11).last_entity_id
    builder.add_hazard((0, 0), "spikes", damage=2)
    builder.add_hazard((1, 1), "lava", damage=5)

    world = world_from(builder)
    world = step_agent(world, first_agent, Action.WAIT)
    world = step_agent(world, second_agent, Action.WAIT)

    assert health_of(world, first_agent) == 3
    assert health_of(world, second_agent) == 1


def test_patrol_speed_damage_applies_on_each_substep_contact() -> None:
    builder = grid(4, 1)
    agent = builder.add_agent((1, 0), health=10).last_entity_id
    monster = builder.add_monster(
        (0, 0), damage=3, patrol_direction="right", patrol_speed=2
    ).last_entity_id

    world = step_agent(world_from(builder), agent, Action.WAIT)

    assert position_of(world, monster) == (2, 0)
    assert health_of(world, agent) == 7

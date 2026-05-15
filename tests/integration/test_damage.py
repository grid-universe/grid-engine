import pytest

from grid_universe.env import Action
from grid_universe.gridstate.entity import Entity
from grid_universe.gridstate.factories import (
    create_agent,
    create_hazard,
    create_immunity_effect,
    create_monster,
)
from grid_universe.plugins.damage.components import Damage, Dead, Health
from grid_universe.plugins.overlap.components import Body

from tests.integration.helpers import (
    entity_id,
    grid,
    health_of,
    position_of,
    step_agent,
    terminal_state,
    world_from,
)


def test_contact_damage_reduces_health_and_accumulates_multiple_sources() -> None:
    gridstate = grid(3, 1)
    agent = create_agent(health=10)
    hazard = create_hazard("spikes", damage=3)
    monster = create_hazard("monster", damage=4)
    gridstate.add((0, 0), agent)
    gridstate.add((1, 0), hazard)
    gridstate.add((1, 0), monster)

    world = step_agent(world_from(gridstate), agent, Action.RIGHT)

    assert position_of(world, agent) == (1, 0)
    assert health_of(world, agent) == 3
    assert not world.has(entity_id(agent), Dead)


def test_damage_is_clamped_at_zero_and_marks_entity_dead() -> None:
    gridstate = grid(3, 1)
    agent = create_agent(health=6)
    hazard = create_hazard("lava", damage=10)
    gridstate.add((0, 0), agent)
    gridstate.add((1, 0), hazard)

    world = step_agent(world_from(gridstate), agent, Action.RIGHT)

    assert health_of(world, agent) == 0
    assert world.has(entity_id(agent), Dead)
    assert terminal_state(world).lose


def test_lethal_damage_sets_health_to_zero_even_without_damage_amount() -> None:
    gridstate = grid(3, 1)
    agent = create_agent(health=10)
    hazard = create_hazard("lava", damage=0, lethal=True)
    gridstate.add((0, 0), agent)
    gridstate.add((1, 0), hazard)

    world = step_agent(world_from(gridstate), agent, Action.RIGHT)

    assert health_of(world, agent) == 0
    assert world.has(entity_id(agent), Dead)
    assert terminal_state(world).lose


def test_zero_damage_has_no_effect_and_negative_damage_raises() -> None:
    gridstate = grid(3, 1)
    agent = create_agent(health=5)
    zero_damage = create_hazard("mist", damage=0)
    gridstate.add((0, 0), agent)
    gridstate.add((1, 0), zero_damage)

    world = step_agent(world_from(gridstate), agent, Action.RIGHT)

    assert health_of(world, agent) == 5
    assert not world.has(entity_id(agent), Dead)

    gridstate = grid(3, 1)
    agent = create_agent(health=5)
    negative_damage = Entity(body=Body(), damage=Damage(-1))
    gridstate.add((0, 0), agent)
    gridstate.add((1, 0), negative_damage)

    with pytest.raises(ValueError, match="negative damage"):
        step_agent(world_from(gridstate), agent, Action.RIGHT)


def test_immunity_blocks_damage_once_then_expires() -> None:
    gridstate = grid(3, 1)
    agent = create_agent(health=5)
    immunity = create_immunity_effect(usage=1)
    hazard = create_hazard("spikes", damage=2)
    gridstate.add((0, 0), agent)
    gridstate.add((0, 0), immunity)
    gridstate.add((1, 0), hazard)

    world = world_from(gridstate)
    world = step_agent(world, agent, Action.PICK_UP)
    world = step_agent(world, agent, Action.RIGHT)

    assert health_of(world, agent) == 5

    world = step_agent(world, agent, Action.WAIT)

    assert health_of(world, agent) == 3


def test_no_damage_when_not_in_contact_or_without_health() -> None:
    gridstate = grid(3, 1)
    agent = create_agent(health=7)
    hazard = create_hazard("spikes", damage=5)
    gridstate.add((0, 0), agent)
    gridstate.add((2, 0), hazard)

    world = step_agent(world_from(gridstate), agent, Action.WAIT)

    assert health_of(world, agent) == 7

    gridstate = grid(3, 1)
    agent = create_agent()
    agent.health = None
    hazard = create_hazard("spikes", damage=5)
    gridstate.add((0, 0), agent)
    gridstate.add((0, 0), hazard)

    world = step_agent(world_from(gridstate), agent, Action.WAIT)

    assert world.get(entity_id(agent), Health) is None


def test_multiple_agents_take_damage_at_their_own_positions_each_step() -> None:
    gridstate = grid(3, 3)
    first_agent = create_agent(health=7)
    second_agent = create_agent(health=11)
    first_hazard = create_hazard("spikes", damage=2)
    second_hazard = create_hazard("lava", damage=5)
    gridstate.add((0, 0), first_agent)
    gridstate.add((0, 0), first_hazard)
    gridstate.add((1, 1), second_agent)
    gridstate.add((1, 1), second_hazard)

    world = world_from(gridstate)
    world = step_agent(world, first_agent, Action.WAIT)
    world = step_agent(world, second_agent, Action.WAIT)

    assert health_of(world, first_agent) == 3
    assert health_of(world, second_agent) == 1


def test_patrol_speed_damage_applies_on_each_substep_contact() -> None:
    gridstate = grid(4, 1)
    agent = create_agent(health=10)
    monster = create_monster(damage=3, patrol_direction="right", patrol_speed=2)
    gridstate.add((1, 0), agent)
    gridstate.add((0, 0), monster)

    world = step_agent(world_from(gridstate), agent, Action.WAIT)

    assert position_of(world, monster) == (2, 0)
    assert health_of(world, agent) == 7

from grid_universe.env import Action
from grid_universe.gridstate.factories import (
    create_agent,
    create_hazard,
    create_immunity_effect,
    create_phasing_effect,
    create_wall,
)
from grid_universe.plugins.effect_immunity.components import Immunity
from grid_universe.plugins.effect_phasing.components import Phasing
from grid_universe.plugins.effect.components import TimeLimit, UsageLimit

from tests.integration.helpers import (
    entity_id,
    grid,
    health_of,
    position_of,
    status_effects_of,
    step_agent,
    world_from,
)


def test_time_limited_phasing_powerup_expires_and_is_cleaned_up() -> None:
    gridstate = grid(4, 1)
    agent = create_agent()
    phasing = create_phasing_effect(time=2)
    wall = create_wall()
    gridstate.add((0, 0), agent)
    gridstate.add((0, 0), phasing)
    gridstate.add((1, 0), wall)

    world = world_from(gridstate)
    world = step_agent(world, agent, Action.PICK_UP)
    effect_id = next(iter(status_effects_of(world, agent)))

    assert world.get(effect_id, Phasing) == Phasing()
    assert world.get(effect_id, TimeLimit) == TimeLimit(2)

    world = step_agent(world, agent, Action.WAIT)
    assert world.get(effect_id, TimeLimit) == TimeLimit(1)

    world = step_agent(world, agent, Action.WAIT)
    assert effect_id not in status_effects_of(world, agent)
    assert effect_id not in world.entities


def test_unlimited_and_usage_limited_immunity_stack_independently() -> None:
    gridstate = grid(4, 1)
    agent = create_agent(health=10)
    unlimited = create_immunity_effect()
    limited = create_immunity_effect(usage=1)
    hazard = create_hazard("spikes", damage=3)
    gridstate.add((0, 0), agent)
    gridstate.add((0, 0), unlimited)
    gridstate.add((0, 0), limited)
    gridstate.add((1, 0), hazard)

    world = world_from(gridstate)
    world = step_agent(world, agent, Action.PICK_UP)
    effect_ids = status_effects_of(world, agent)

    assert len(effect_ids) == 2
    assert sum(1 for effect_id in effect_ids if world.has(effect_id, Immunity)) == 2
    assert sum(1 for effect_id in effect_ids if world.has(effect_id, UsageLimit)) == 1

    world = step_agent(world, agent, Action.RIGHT)
    world = step_agent(world, agent, Action.WAIT)

    assert health_of(world, agent) == 10
    assert any(
        world.has(effect_id, Immunity) and not world.has(effect_id, UsageLimit)
        for effect_id in status_effects_of(world, agent)
    )


def test_powerups_with_expired_limits_are_not_granted() -> None:
    gridstate = grid(3, 1)
    agent = create_agent()
    expired_time = create_phasing_effect(time=0)
    expired_usage = create_immunity_effect(usage=-2)
    gridstate.add((0, 0), agent)
    gridstate.add((0, 0), expired_time)
    gridstate.add((0, 0), expired_usage)

    world = step_agent(world_from(gridstate), agent, Action.PICK_UP)

    assert status_effects_of(world, agent) == set()
    assert position_of(world, expired_time) is None
    assert position_of(world, expired_usage) is None


def test_non_collectible_powerup_is_not_granted() -> None:
    gridstate = grid(3, 1)
    agent = create_agent()
    powerup = create_immunity_effect()
    powerup.collectible = None
    gridstate.add((0, 0), agent)
    gridstate.add((0, 0), powerup)

    world = step_agent(world_from(gridstate), agent, Action.PICK_UP)

    assert status_effects_of(world, agent) == set()
    assert position_of(world, powerup) == (0, 0)


def test_status_effects_are_isolated_between_agents() -> None:
    gridstate = grid(5, 1)
    first_agent = create_agent()
    second_agent = create_agent()
    immunity = create_immunity_effect(usage=2)
    phasing = create_phasing_effect(time=2)
    gridstate.add((0, 0), first_agent)
    gridstate.add((0, 0), immunity)
    gridstate.add((2, 0), second_agent)
    gridstate.add((2, 0), phasing)

    world = world_from(gridstate)
    world = step_agent(world, first_agent, Action.PICK_UP)
    world = step_agent(world, second_agent, Action.PICK_UP)

    assert len(status_effects_of(world, first_agent)) == 1
    assert len(status_effects_of(world, second_agent)) == 1
    assert status_effects_of(world, first_agent).isdisjoint(
        status_effects_of(world, second_agent)
    )

    world = step_agent(world, first_agent, Action.WAIT)
    world = step_agent(world, second_agent, Action.WAIT)

    assert len(status_effects_of(world, first_agent)) == 1
    assert status_effects_of(world, second_agent) == set()


def test_phasing_effect_applies_on_first_move_after_pickup() -> None:
    gridstate = grid(3, 1)
    agent = create_agent()
    phasing = create_phasing_effect(time=2)
    wall = create_wall()
    gridstate.add((0, 0), agent)
    gridstate.add((0, 0), phasing)
    gridstate.add((1, 0), wall)

    world = world_from(gridstate)
    world = step_agent(world, agent, Action.PICK_UP)
    world = step_agent(world, agent, Action.RIGHT)

    assert position_of(world, agent) == (1, 0)
    assert entity_id(phasing) not in world.entities

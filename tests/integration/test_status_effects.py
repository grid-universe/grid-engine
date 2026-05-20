from grid_universe.env import Action
from grid_universe.plugins.effect_immunity.components import Immunity
from grid_universe.plugins.effect_phasing.components import Phasing
from grid_universe.plugins.effect.components import TimeLimit, UsageLimit
from grid_universe.plugins.appearance.components import Appearance
from grid_universe.plugins.effect_immunity.components import GrantsImmunity

from tests.integration.helpers import (
    grid,
    health_of,
    position_of,
    status_effects_of,
    step_agent,
    world_from,
)


def test_time_limited_phasing_powerup_expires_and_is_cleaned_up() -> None:
    builder = grid(4, 1)
    agent = builder.add_agent((0, 0)).last_entity_id
    builder.add_phasing((0, 0), time=2)
    builder.add_wall((1, 0))

    world = world_from(builder)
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
    builder = grid(4, 1)
    agent = builder.add_agent((0, 0), health=10).last_entity_id
    builder.add_immunity((0, 0))
    builder.add_immunity((0, 0), usage=1)
    builder.add_hazard((1, 0), "spikes", damage=3)

    world = world_from(builder)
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
    builder = grid(3, 1)
    agent = builder.add_agent((0, 0)).last_entity_id
    expired_time = builder.add_phasing((0, 0), time=0).last_entity_id
    expired_usage = builder.add_immunity((0, 0), usage=-2).last_entity_id

    world = step_agent(world_from(builder), agent, Action.PICK_UP)

    assert status_effects_of(world, agent) == set()
    assert position_of(world, expired_time) is None
    assert position_of(world, expired_usage) is None


def test_non_collectible_powerup_is_not_granted() -> None:
    builder = grid(3, 1)
    agent = builder.add_agent((0, 0)).last_entity_id
    powerup = builder.add(
        (0, 0),
        Appearance(name="shield", icon=True, priority=4),
        GrantsImmunity(),
    ).last_entity_id

    world = step_agent(world_from(builder), agent, Action.PICK_UP)

    assert status_effects_of(world, agent) == set()
    assert position_of(world, powerup) == (0, 0)


def test_status_effects_are_isolated_between_agents() -> None:
    builder = grid(5, 1)
    first_agent = builder.add_agent((0, 0)).last_entity_id
    second_agent = builder.add_agent((2, 0)).last_entity_id
    builder.add_immunity((0, 0), usage=2)
    builder.add_phasing((2, 0), time=2)

    world = world_from(builder)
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
    builder = grid(3, 1)
    agent = builder.add_agent((0, 0)).last_entity_id
    phasing = builder.add_phasing((0, 0), time=2).last_entity_id
    builder.add_wall((1, 0))

    world = world_from(builder)
    world = step_agent(world, agent, Action.PICK_UP)
    world = step_agent(world, agent, Action.RIGHT)

    assert position_of(world, agent) == (1, 0)
    assert phasing not in world.entities

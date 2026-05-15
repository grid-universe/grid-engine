from grid_universe.plugins.agent.actions import WaitAction
from grid_universe.plugins.movement.actions import MoveAction
from grid_universe.plugins.agent.resources import AgentAction
from grid_universe.plugins.effect_speed_boost.components import (
    GrantsSpeedBoost,
    SpeedBoost,
)
from grid_universe.plugins.effect_speed_boost.systems import (
    collect_speed_boost_powerups_system,
    speed_boost_budget_system,
)
from grid_universe.plugins.lifecycle.intents import RemoveEntityIntent
from grid_universe.plugins.movement.intents import OverrideMoveBudgetIntent
from grid_universe.plugins.movement.resources import MoveBudget
from grid_universe.plugins.movement.systems import apply_move_budget_overrides_system
from grid_universe.plugins.pickup.events import ItemCollected
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.status.components import Status, UsageLimit
from grid_universe.plugins.status.intents import (
    GrantStatusEffectIntent,
    UseStatusEffectIntent,
)
from grid_universe.plugins.status.resources import StatusEffectUses
from grid_universe.plugins.status.systems import apply_status_effect_uses_system
from tests.plugins.helpers import add_entity, make_world


def test_collect_speed_boost_powerups_system_spawns_active_effect() -> None:
    world = make_world()
    collector_id = add_entity(world, None, Status(set()))
    item_id = add_entity(world, None, GrantsSpeedBoost(move_budget=3), UsageLimit(2))
    world.events.emit(ItemCollected(collector_id, item_id))

    collect_speed_boost_powerups_system(world)

    grant_intents = world.intents.get(GrantStatusEffectIntent)
    assert len(grant_intents) == 1
    effect_id = grant_intents[0].effect_id
    assert grant_intents == [GrantStatusEffectIntent(collector_id, effect_id)]
    assert world.get(effect_id, SpeedBoost) == SpeedBoost(move_budget=3)
    assert world.get(effect_id, UsageLimit) == UsageLimit(2)
    assert world.intents.get(RemoveEntityIntent) == [RemoveEntityIntent(item_id)]


def test_collect_speed_boost_powerups_system_removes_item_without_status() -> None:
    world = make_world()
    collector_id = add_entity(world)
    item_id = add_entity(world, None, GrantsSpeedBoost(move_budget=3))
    world.events.emit(ItemCollected(collector_id, item_id))

    collect_speed_boost_powerups_system(world)

    assert world.intents.get(GrantStatusEffectIntent) == []
    assert world.intents.get(RemoveEntityIntent) == [RemoveEntityIntent(item_id)]


def test_speed_boost_budget_system_overrides_move_budget() -> None:
    world = make_world()
    agent_id = add_entity(world, Position(0, 0))
    effect_id = add_entity(world, None, SpeedBoost(move_budget=3))
    world.add_component(agent_id, Status({effect_id}))
    world.resources.add(AgentAction(MoveAction("right"), agent_id))
    world.resources.get(MoveBudget).count = 5

    speed_boost_budget_system(world)
    apply_move_budget_overrides_system(world)

    assert world.resources.get(MoveBudget).count == 3


def test_speed_boost_budget_system_consumes_usage_limited_effect() -> None:
    world = make_world()
    agent_id = add_entity(world, Position(0, 0))
    effect_id = add_entity(world, None, SpeedBoost(move_budget=2), UsageLimit(2))
    world.add_component(agent_id, Status({effect_id}))
    world.resources.add(AgentAction(MoveAction("right"), agent_id))

    speed_boost_budget_system(world)

    assert world.intents.get(OverrideMoveBudgetIntent) == [
        OverrideMoveBudgetIntent(value=2)
    ]
    assert world.intents.get(UseStatusEffectIntent) == [
        UseStatusEffectIntent(effect_id)
    ]
    apply_move_budget_overrides_system(world)

    assert world.resources.get(MoveBudget).count == 2

    apply_status_effect_uses_system(world)

    assert world.get(effect_id, UsageLimit) == UsageLimit(1)
    assert world.resources.get(StatusEffectUses).effect_ids == []


def test_speed_boost_budget_system_does_nothing_without_status() -> None:
    world = make_world()
    agent_id = add_entity(world, Position(0, 0))
    world.resources.add(AgentAction(MoveAction("right"), agent_id))

    speed_boost_budget_system(world)

    assert world.resources.get(MoveBudget).count == 1


def test_speed_boost_budget_system_only_applies_to_movement_actions() -> None:
    world = make_world()
    agent_id = add_entity(world, Position(0, 0))
    effect_id = add_entity(world, None, SpeedBoost(move_budget=3), UsageLimit(1))
    world.add_component(agent_id, Status({effect_id}))
    world.resources.add(AgentAction(WaitAction(), agent_id))

    speed_boost_budget_system(world)

    assert world.intents.get(OverrideMoveBudgetIntent) == []
    assert world.intents.get(UseStatusEffectIntent) == []

from grid_universe.plugins.agent.actions import WaitAction
from grid_universe.plugins.pickup.actions import PickupAction
from grid_universe.plugins.agent.resources import AgentAction
from grid_universe.plugins.effect_speed_boost.components import (
    GrantsSpeedBoost,
    SpeedBoost,
)
from grid_universe.plugins.effect_speed_boost.systems import (
    collect_speed_boost_powerups_system,
)
from grid_universe.plugins.inventory.components import Inventory
from grid_universe.plugins.inventory.intents import AddInventoryItemIntent
from grid_universe.plugins.inventory.systems import add_inventory_items_system
from grid_universe.plugins.lifecycle.intents import RemoveEntityIntent
from grid_universe.plugins.metadata.commands import add_tag, publish_entity_state
from grid_universe.plugins.metadata.components import EntityPublishedState, Tags
from grid_universe.plugins.pickup.components import Collectible
from grid_universe.plugins.pickup.events import ItemCollected
from grid_universe.plugins.pickup.systems import (
    collect_at_position,
    pickup_system,
)
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.systems import apply_position_action_intents_system
from grid_universe.plugins.score.components import Reward
from grid_universe.plugins.score.resources import Score
from grid_universe.plugins.score.systems import collected_reward_system
from grid_universe.plugins.effect.components import Status, UsageLimit
from grid_universe.plugins.effect.systems import grant_effects_system
from tests.plugins.helpers import add_entity, make_world


def test_collect_at_position_emits_collection_and_removes_collectible_position() -> (
    None
):
    world = make_world()
    agent_id = add_entity(world, Position(0, 0), Inventory(set()))
    item_id = add_entity(world, Position(0, 0), Collectible())

    collect_at_position(world, agent_id)
    apply_position_action_intents_system(world)

    assert world.get(agent_id, Inventory) == Inventory(set())
    assert world.get(item_id, Collectible) is None
    assert world.get(item_id, Position) is None
    assert world.events.get(ItemCollected) == [ItemCollected(agent_id, item_id)]


def test_collect_at_position_removes_collectible_metadata() -> None:
    world = make_world()
    agent_id = add_entity(world, Position(0, 0), Inventory(set()))
    item_id = add_entity(world, Position(0, 0), Collectible())
    add_tag(world, item_id, "collectible")
    publish_entity_state(world, item_id, "collectible", True)
    publish_entity_state(world, item_id, "item_type", "coin")

    collect_at_position(world, agent_id)

    assert world.get(item_id, Tags) is None
    assert world.get(item_id, EntityPublishedState) == EntityPublishedState(
        {"item_type": "coin"}
    )


def test_collect_at_position_awards_reward_collectibles() -> None:
    world = make_world()
    agent_id = add_entity(world, Position(0, 0), Inventory(set()))
    item_id = add_entity(world, Position(0, 0), Collectible(), Reward(10))

    collect_at_position(world, agent_id)
    apply_position_action_intents_system(world)
    collected_reward_system(world)

    assert world.resources.get(Score).value == 10
    assert world.get(agent_id, Inventory) == Inventory(set())
    assert world.get(item_id, Reward) == Reward(10)


def test_collect_at_position_adds_effect_collectible_to_status() -> None:
    world = make_world()
    agent_id = add_entity(world, Position(0, 0), Status(set()))
    effect_id = add_entity(
        world,
        Position(0, 0),
        Collectible(),
        GrantsSpeedBoost(move_budget=2),
        UsageLimit(3),
    )

    collect_at_position(world, agent_id)
    apply_position_action_intents_system(world)
    collect_speed_boost_powerups_system(world)
    grant_effects_system(world)

    status = world.get(agent_id, Status)
    assert status is not None
    active_effect_id = next(iter(status.effect_ids))
    assert active_effect_id != effect_id
    assert world.get(active_effect_id, SpeedBoost) == SpeedBoost(move_budget=2)
    assert world.get(active_effect_id, UsageLimit) == UsageLimit(3)
    assert world.intents.get(RemoveEntityIntent) == [RemoveEntityIntent(effect_id)]


def test_inventory_add_items_system_adds_intended_items() -> None:
    world = make_world()
    agent_id = add_entity(world, Position(0, 0), Inventory(set()))
    item_id = add_entity(world, None)
    world.intents.emit(AddInventoryItemIntent(agent_id, item_id))

    add_inventory_items_system(world)

    assert world.get(agent_id, Inventory) == Inventory({item_id})


def test_pickup_system_only_collects_on_pick_up_action() -> None:
    world = make_world()
    agent_id = add_entity(world, Position(0, 0), Inventory(set()))
    item_id = add_entity(world, Position(0, 0), Collectible())
    world.resources.add(AgentAction(WaitAction(), agent_id))

    pickup_system(world)

    assert world.get(item_id, Collectible) == Collectible()

    world.resources.add(AgentAction(PickupAction(), agent_id))
    pickup_system(world)

    assert world.get(item_id, Collectible) is None


def test_collect_at_position_ignores_entities_without_position_or_items() -> None:
    world = make_world()
    agent_id = add_entity(world, None)

    collect_at_position(world, agent_id)

    assert world.events.get(ItemCollected) == []

    agent_id = add_entity(world, Position(1, 1))

    collect_at_position(world, agent_id)

    assert world.events.get(ItemCollected) == []

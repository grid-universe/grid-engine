from grid_universe.env import Action
from grid_universe.plugins.inventory.components import InventoryItem
from grid_universe.plugins.pickup.components import Collectible

from tests.integration.helpers import (
    grid,
    inventory_of,
    position_of,
    score_of,
    step_agent,
    world_from,
)


def test_pickup_collects_generic_item_into_inventory() -> None:
    builder = grid(3, 3, objectives=("collect", "exit"))
    agent = builder.add_agent((1, 1)).last_entity_id
    item = builder.add((1, 1), Collectible(), InventoryItem()).last_entity_id

    world = step_agent(world_from(builder), agent, Action.PICK_UP)

    assert position_of(world, item) is None
    assert item in inventory_of(world, agent)


def test_pickup_rewardable_item_adds_score_and_inventory() -> None:
    builder = grid(3, 3, objectives=("collect", "exit"))
    agent = builder.add_agent((1, 1)).last_entity_id
    coin = builder.add_coin((1, 1), reward=10).last_entity_id

    world = step_agent(world_from(builder), agent, Action.PICK_UP)

    assert position_of(world, coin) is None
    assert coin in inventory_of(world, agent)
    assert score_of(world) == 10


def test_pickup_collects_multiple_inventory_items_once() -> None:
    builder = grid(3, 3, objectives=("collect", "exit"))
    agent = builder.add_agent((1, 1)).last_entity_id
    item = builder.add((1, 1), Collectible(), InventoryItem()).last_entity_id
    coin = builder.add_coin((1, 1), reward=10).last_entity_id
    core = builder.add_core((1, 1), required=True).last_entity_id

    world = step_agent(world_from(builder), agent, Action.PICK_UP)

    assert inventory_of(world, agent) == {
        item,
        coin,
        core,
    }
    assert score_of(world) == 10
    assert position_of(world, item) is None
    assert position_of(world, coin) is None
    assert position_of(world, core) is None

    world = step_agent(world, agent, Action.PICK_UP)

    assert inventory_of(world, agent) == {
        item,
        coin,
        core,
    }
    assert score_of(world) == 10

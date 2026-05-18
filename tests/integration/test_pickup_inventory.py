from grid_universe.env import Action
from grid_universe.gridstate.entity import Entity
from grid_universe.gridstate.factories import (
    create_agent,
    create_coin,
    create_core,
)
from grid_universe.plugins.inventory.components import InventoryItem
from grid_universe.plugins.pickup.components import Collectible

from tests.integration.helpers import (
    entity_id,
    grid,
    inventory_of,
    position_of,
    score_of,
    step_agent,
    world_from,
)


def test_pickup_collects_generic_item_into_inventory() -> None:
    gridstate = grid(3, 3, objectives=("collect", "exit"))
    agent = create_agent()
    item = Entity(collectible=Collectible(), inventory_item=InventoryItem())
    gridstate.add((1, 1), agent)
    gridstate.add((1, 1), item)

    world = step_agent(world_from(gridstate), agent, Action.PICK_UP)

    assert position_of(world, item) is None
    assert entity_id(item) in inventory_of(world, agent)


def test_pickup_rewardable_item_adds_score_and_inventory() -> None:
    gridstate = grid(3, 3, objectives=("collect", "exit"))
    agent = create_agent()
    coin = create_coin(reward=10)
    gridstate.add((1, 1), agent)
    gridstate.add((1, 1), coin)

    world = step_agent(world_from(gridstate), agent, Action.PICK_UP)

    assert position_of(world, coin) is None
    assert entity_id(coin) in inventory_of(world, agent)
    assert score_of(world) == 10


def test_pickup_collects_multiple_inventory_items_once() -> None:
    gridstate = grid(3, 3, objectives=("collect", "exit"))
    agent = create_agent()
    item = Entity(collectible=Collectible(), inventory_item=InventoryItem())
    coin = create_coin(reward=10)
    core = create_core(required=True)
    gridstate.add((1, 1), agent)
    gridstate.add((1, 1), item)
    gridstate.add((1, 1), coin)
    gridstate.add((1, 1), core)

    world = step_agent(world_from(gridstate), agent, Action.PICK_UP)

    assert inventory_of(world, agent) == {
        entity_id(item),
        entity_id(coin),
        entity_id(core),
    }
    assert score_of(world) == 10
    assert position_of(world, item) is None
    assert position_of(world, coin) is None
    assert position_of(world, core) is None

    world = step_agent(world, agent, Action.PICK_UP)

    assert inventory_of(world, agent) == {
        entity_id(item),
        entity_id(coin),
        entity_id(core),
    }
    assert score_of(world) == 10

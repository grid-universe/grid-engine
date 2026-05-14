from grid_universe.plugins.agent.actions import WaitAction
from grid_universe.plugins.doorkey.actions import UseKeyAction
from grid_universe.plugins.agent.resources import AgentAction
from grid_universe.plugins.blocking.components import Blocking
from grid_universe.plugins.blocking.intents import RemoveBlockingIntent
from grid_universe.plugins.blocking.systems import remove_blocking_system
from grid_universe.plugins.doorkey.components import Key, Locked
from grid_universe.plugins.doorkey.events import EntityUnlocked
from grid_universe.plugins.doorkey.intents import UnlockIntent
from grid_universe.plugins.doorkey.systems import (
    collect_keys_system,
    unlock_system,
    collect_unlock_intents_system,
)
from grid_universe.plugins.inventory.components import Inventory
from grid_universe.plugins.inventory.intents import (
    AddInventoryItemIntent,
    RemoveInventoryItemIntent,
)
from grid_universe.plugins.inventory.systems import remove_inventory_items_system
from grid_universe.plugins.lifecycle.intents import RemoveEntityIntent
from grid_universe.plugins.pickup.events import ItemCollected
from grid_universe.plugins.position.components import Position
from tests.plugins.helpers import add_entity, make_world


def test_collect_keys_system_adds_collected_keys_to_inventory() -> None:
    world = make_world()
    agent_id = add_entity(world, Position(1, 1), Inventory(set()))
    key_id = add_entity(world, None, Key("red"))
    world.events.emit(ItemCollected(agent_id, key_id))

    collect_keys_system(world)

    assert world.intents.get(AddInventoryItemIntent) == [
        AddInventoryItemIntent(agent_id, key_id)
    ]
    assert world.intents.get(RemoveEntityIntent) == []


def test_collect_keys_system_removes_keys_when_collector_has_no_inventory() -> None:
    world = make_world()
    agent_id = add_entity(world, Position(1, 1))
    key_id = add_entity(world, None, Key("red"))
    world.events.emit(ItemCollected(agent_id, key_id))

    collect_keys_system(world)

    assert world.intents.get(AddInventoryItemIntent) == []
    assert world.intents.get(RemoveEntityIntent) == [RemoveEntityIntent(key_id)]


def test_collect_unlock_intents_system_unlocks_adjacent_locked_entity_with_matching_key() -> (
    None
):
    world = make_world()
    agent_id = add_entity(world, Position(1, 1), Inventory(set()))
    key_id = add_entity(world, None, Key("red"))
    door_id = add_entity(world, Position(2, 1), Locked("red"), Blocking())
    world.components(Inventory)[agent_id] = Inventory({key_id})
    world.resources.add(AgentAction(UseKeyAction(), agent_id))

    collect_unlock_intents_system(world)

    assert world.intents.get(UnlockIntent) == [UnlockIntent(agent_id, door_id, key_id)]
    assert world.get(door_id, Locked) == Locked("red")
    assert world.get(key_id, Key) == Key("red")
    assert world.events.get(EntityUnlocked) == []

    unlock_system(world)

    assert world.get(door_id, Locked) is None
    assert world.get(key_id, Key) is None
    assert world.get(door_id, Blocking) == Blocking()
    assert world.get(agent_id, Inventory) == Inventory({key_id})
    assert world.intents.get(RemoveBlockingIntent) == [RemoveBlockingIntent(door_id)]
    assert world.intents.get(RemoveInventoryItemIntent) == [
        RemoveInventoryItemIntent(agent_id, key_id)
    ]
    assert world.intents.get(RemoveEntityIntent) == [RemoveEntityIntent(key_id)]
    assert world.events.get(EntityUnlocked) == [EntityUnlocked(door_id, key_id)]

    remove_blocking_system(world)
    remove_inventory_items_system(world)

    assert world.get(door_id, Blocking) is None
    assert world.get(agent_id, Inventory) == Inventory(set())


def test_collect_unlock_intents_system_can_unlock_current_tile() -> None:
    world = make_world()
    agent_id = add_entity(world, Position(1, 1), Inventory(set()))
    key_id = add_entity(world, None, Key("red"))
    locked_id = add_entity(world, Position(1, 1), Locked("red"), Blocking())
    world.components(Inventory)[agent_id] = Inventory({key_id})
    world.resources.add(AgentAction(UseKeyAction(), agent_id))

    collect_unlock_intents_system(world)
    unlock_system(world)

    assert world.get(locked_id, Locked) is None


def test_collect_unlock_intents_system_ignores_wrong_action_or_missing_key() -> None:
    world = make_world()
    agent_id = add_entity(world, Position(1, 1), Inventory(set()))
    door_id = add_entity(world, Position(2, 1), Locked("red"), Blocking())
    world.resources.add(AgentAction(WaitAction(), agent_id))

    collect_unlock_intents_system(world)

    assert world.get(door_id, Locked) == Locked("red")

    world.resources.add(AgentAction(UseKeyAction(), agent_id))
    collect_unlock_intents_system(world)

    assert world.get(door_id, Locked) == Locked("red")

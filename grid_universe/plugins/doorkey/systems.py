from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.plugins.agent.resources import AgentAction
from grid_universe.plugins.blocking.intents import RemoveBlockingIntent
from grid_universe.plugins.doorkey.actions import UseKeyAction
from grid_universe.plugins.doorkey.components import Key, Locked
from grid_universe.plugins.doorkey.events import EntityUnlocked
from grid_universe.plugins.doorkey.intents import UnlockIntent
from grid_universe.plugins.inventory.components import Inventory
from grid_universe.plugins.inventory.intents import (
    AddInventoryItemIntent,
    RemoveInventoryItemIntent,
)
from grid_universe.plugins.lifecycle.intents import RemoveEntityIntent
from grid_universe.plugins.pickup.events import ItemCollected
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.queries import entities_with_components_at


def _key_with_id(
    world: World,
    inventory: Inventory,
    key_id: str,
    used_key_ids: set[EntityID],
) -> EntityID | None:
    keys = world.components(Key)
    for item_id in inventory.item_ids:
        if item_id in used_key_ids:
            continue
        key = keys.get(item_id)
        if key is not None and key.key_id == key_id:
            return item_id
    return None


def collect_keys_system(world: World) -> None:
    for event in world.events.read(ItemCollected, "grid.doorkey.collect_keys"):
        if not world.has(event.item_id, Key):
            continue
        if world.get(event.collector_id, Inventory) is None:
            world.intents.emit(RemoveEntityIntent(event.item_id))
            continue
        world.intents.emit(AddInventoryItemIntent(event.collector_id, event.item_id))


def collect_unlock_intents_system(world: World) -> None:
    context = world.resources.get(AgentAction)
    if not isinstance(context.action, UseKeyAction):
        return
    position = world.get(context.agent_id, Position)
    inventory = world.get(context.agent_id, Inventory)
    if position is None or inventory is None:
        return
    used_key_ids: set[EntityID] = set()
    for dx, dy in [(0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)]:
        target = Position(position.x + dx, position.y + dy)
        for locked_id in entities_with_components_at(world, target, Locked):
            locked = world.components(Locked)[locked_id]
            key_id = _key_with_id(world, inventory, locked.key_id, used_key_ids)
            if key_id is None:
                continue
            used_key_ids.add(key_id)
            world.intents.emit(UnlockIntent(context.agent_id, locked_id, key_id))


def unlock_system(world: World) -> None:
    for intent in world.intents.drain(UnlockIntent):
        world.remove_component(intent.locked_id, Locked)
        world.remove_component(intent.key_id, Key)
        world.intents.emit(RemoveBlockingIntent(intent.locked_id))
        world.intents.emit(RemoveInventoryItemIntent(intent.agent_id, intent.key_id))
        world.intents.emit(RemoveEntityIntent(intent.key_id))
        world.events.emit(EntityUnlocked(intent.locked_id, intent.key_id))

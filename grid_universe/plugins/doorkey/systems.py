from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.plugins.agent.resources import AgentAction
from grid_universe.plugins.blocking.intents import RemoveBlockingIntent
from grid_universe.plugins.doorkey.actions import UseKeyAction
from grid_universe.plugins.doorkey.components import Key, Locked
from grid_universe.plugins.doorkey.messages import EntityUnlocked
from grid_universe.plugins.doorkey.intents import UnlockIntent
from grid_universe.plugins.inventory.components import Inventory
from grid_universe.plugins.inventory.intents import (
    RemoveInventoryItemIntent,
)
from grid_universe.plugins.lifecycle.intents import RemoveEntityIntent
from grid_universe.plugins.metadata.ops import (
    add_tag,
    publish_entity_state,
    remove_group,
    remove_tag,
    set_group,
)
from grid_universe.plugins.pickup.messages import ItemCollected
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.queries import entities_with_components_at

COLLECT_KEYS_READER = "grid.doorkey.collect_keys"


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
    for message in world.messages.read(ItemCollected, COLLECT_KEYS_READER):
        if not world.has(message.item_id, Key):
            continue
        if world.get(message.collector_id, Inventory) is None:
            world.intents.emit(RemoveEntityIntent(message.item_id))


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
        world.commands.remove_component(intent.locked_id, Locked)
        world.commands.remove_component(intent.key_id, Key)
        remove_tag(world, intent.locked_id, "locked")
        remove_group(world, intent.locked_id, "key")
        world.intents.emit(RemoveBlockingIntent(intent.locked_id))
        world.intents.emit(RemoveInventoryItemIntent(intent.agent_id, intent.key_id))
        world.intents.emit(RemoveEntityIntent(intent.key_id))
        world.messages.emit(EntityUnlocked(intent.locked_id, intent.key_id))


def publish_metadata_system(world: World) -> None:
    for entity_id, key in world.components(Key).items():
        set_group(world, entity_id, "key", key.key_id)
        publish_entity_state(world, entity_id, "item_type", "key")
        publish_entity_state(world, entity_id, "key_id", key.key_id)
    for entity_id, locked in world.components(Locked).items():
        add_tag(world, entity_id, "locked")
        set_group(world, entity_id, "key", locked.key_id)

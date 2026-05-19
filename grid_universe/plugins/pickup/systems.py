from grid_universe.core.world import World
from grid_universe.plugins.agent.resources import AgentAction
from grid_universe.plugins.metadata.ops import (
    add_tag,
    publish_entity_state,
    remove_entity_state,
    remove_tag,
)
from grid_universe.plugins.pickup.actions import PickupAction
from grid_universe.plugins.pickup.components import Collectible
from grid_universe.plugins.pickup.messages import ItemCollected
from grid_universe.plugins.pickup.intents import CollectItemIntent
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.intents import RemovePositionIntent
from grid_universe.plugins.position.queries import entities_with_components_at


def collect_pickup_intents_system(world: World) -> None:
    context = world.resources.get(AgentAction)
    if not isinstance(context.action, PickupAction):
        return
    _collect_at_position(world, context.agent_id)


def apply_pickup_intents_system(world: World) -> None:
    for intent in world.intents.drain(CollectItemIntent):
        if not world.has(intent.item_id, Collectible):
            continue
        world.intents.emit(RemovePositionIntent(intent.item_id))
        world.commands.remove_component(intent.item_id, Collectible)
        remove_tag(world, intent.item_id, "collectible")
        remove_entity_state(world, intent.item_id, "collectible")
        world.messages.emit(ItemCollected(intent.collector_id, intent.item_id))


def _collect_at_position(world: World, entity_id: int) -> None:
    position = world.get(entity_id, Position)
    if position is None:
        return
    collectible_ids = entities_with_components_at(world, position, Collectible)
    if not collectible_ids:
        return
    for collectible_id in collectible_ids:
        world.intents.emit(CollectItemIntent(entity_id, collectible_id))


def publish_metadata_system(world: World) -> None:
    for entity_id in world.components(Collectible):
        add_tag(world, entity_id, "collectible")
        publish_entity_state(world, entity_id, "collectible", True)

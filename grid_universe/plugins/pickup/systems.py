from grid_universe.core.world import World
from grid_universe.plugins.agent.resources import AgentAction
from grid_universe.plugins.metadata.commands import (
    add_tag,
    publish_entity_state,
    remove_entity_state,
    remove_tag,
)
from grid_universe.plugins.pickup.actions import PickupAction
from grid_universe.plugins.pickup.components import Collectible
from grid_universe.plugins.pickup.events import ItemCollected
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.intents import RemovePositionIntent
from grid_universe.plugins.position.queries import entities_with_components_at


def pickup_system(world: World) -> None:
    context = world.resources.get(AgentAction)
    if not isinstance(context.action, PickupAction):
        return
    collect_at_position(world, context.agent_id)


def collect_at_position(world: World, entity_id: int) -> None:
    position = world.get(entity_id, Position)
    if position is None:
        return
    collectible_ids = entities_with_components_at(world, position, Collectible)
    if not collectible_ids:
        return
    for collectible_id in collectible_ids:
        world.intents.emit(RemovePositionIntent(collectible_id))
        world.remove_component(collectible_id, Collectible)
        remove_tag(world, collectible_id, "collectible")
        remove_entity_state(world, collectible_id, "collectible")
        world.events.emit(ItemCollected(entity_id, collectible_id))


def publish_metadata_system(world: World) -> None:
    for entity_id in world.components(Collectible):
        add_tag(world, entity_id, "collectible")
        publish_entity_state(world, entity_id, "collectible", True)

from grid_universe.core.world import World
from grid_universe.plugins.lifecycle.intents import RemoveEntityIntent


def remove_entities_system(world: World) -> None:
    for intent in world.intents.drain(RemoveEntityIntent):
        world.remove_entity(intent.entity_id)

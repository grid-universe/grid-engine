from grid_universe.core.world import World
from grid_universe.plugins.metadata.components import EntityPublishedState
from grid_universe.plugins.metadata.resources import WorldPublishedState


def prepare_published_state_system(world: World) -> None:
    world.resources.get(WorldPublishedState).values.clear()
    world.components(EntityPublishedState).clear()


def metadata_ready_system(world: World) -> None:
    """Ordering barrier for metadata publishers and consumers."""
    pass

from grid_universe.core.world import World
from grid_universe.plugins.metadata.queries import (
    expand_published_entity,
    expand_published_mapping,
    published_entity_states,
)
from grid_universe.plugins.metadata.resources import WorldPublishedState
from grid_universe.plugins.observation_info.resources import (
    ObservationInfo,
)


def build_observation_info_system(world: World) -> None:
    entity_states = published_entity_states(world)
    observation = world.resources.get(ObservationInfo)
    observation.world = expand_published_mapping(
        world.resources.get(WorldPublishedState).values,
        entity_states,
    )
    observation.entities = {
        entity_id: expand_published_entity(entity_id, entity_states)
        for entity_id in sorted(entity_states)
    }

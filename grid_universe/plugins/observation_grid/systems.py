from grid_universe.core.world import World
from grid_universe.plugins.metadata.queries import (
    expand_published_entity,
    expand_published_mapping,
    published_entity_states,
)
from grid_universe.plugins.metadata.resources import WorldPublishedState
from grid_universe.plugins.observation_grid.resources import (
    GridCell,
    GridEntity,
    GridObservation,
)
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.resources import GridConfig


def build_grid_observation_system(world: World) -> None:
    config = world.resources.get(GridConfig)
    entity_states = published_entity_states(world)
    buckets: dict[tuple[int, int], list[GridEntity]] = {}

    for entity_id, position in world.components(Position).items():
        if not _in_bounds(config, position):
            continue
        entity = expand_published_entity(entity_id, entity_states)
        buckets.setdefault((position.x, position.y), []).append(entity)

    grid: list[list[GridCell]] = [
        [tuple() for _ in range(config.height)] for _ in range(config.width)
    ]
    for (x, y), entities in buckets.items():
        grid[x][y] = tuple(sorted(entities, key=_entity_sort_key))

    observation = world.resources.get(GridObservation)
    observation.width = config.width
    observation.height = config.height
    observation.world = expand_published_mapping(
        world.resources.get(WorldPublishedState).values,
        entity_states,
    )
    observation.grid = grid


def _in_bounds(config: GridConfig, position: Position) -> bool:
    return 0 <= position.x < config.width and 0 <= position.y < config.height


def _entity_sort_key(entity: GridEntity) -> int:
    entity_id = entity["id"]
    assert isinstance(entity_id, int)
    return entity_id

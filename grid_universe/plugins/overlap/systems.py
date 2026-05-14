from itertools import combinations

from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.plugins.overlap.events import EntityContacted, EntityOverlapped
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.resources import (
    PositionHistory,
    PositionIndex,
)

EntityPair = tuple[EntityID, EntityID]


def detect_overlap_system(world: World) -> None:
    contact_pairs: set[EntityPair] = set()

    for entity_ids in world.resources.get(PositionIndex).index.values():
        for first_id, second_id in combinations(sorted(entity_ids), 2):
            pair = _pair(first_id, second_id)
            contact_pairs.add(pair)
            world.events.emit(EntityOverlapped(first_id, second_id))
            world.events.emit(EntityContacted(first_id, second_id))

    history = world.resources.get(PositionHistory)
    for first_id, first_position in world.components(Position).items():
        first_previous = history.previous.get(first_id)
        if first_previous is None:
            continue
        for second_id, second_position in world.components(Position).items():
            if second_id <= first_id:
                continue
            second_previous = history.previous.get(second_id)
            if second_previous is None:
                continue
            if not _paths_contact(
                first_id,
                first_position,
                first_previous,
                second_id,
                second_position,
                second_previous,
                history.traversed,
            ):
                continue
            pair = _pair(first_id, second_id)
            if pair not in contact_pairs:
                contact_pairs.add(pair)
                world.events.emit(EntityContacted(first_id, second_id))


def _pair(first_id: EntityID, second_id: EntityID) -> EntityPair:
    return (first_id, second_id) if first_id < second_id else (second_id, first_id)


def _paths_contact(
    first_id: EntityID,
    first_position: Position,
    first_previous: Position,
    second_id: EntityID,
    second_position: Position,
    second_previous: Position,
    traversed: dict[Position, set[EntityID]],
) -> bool:
    first_trail = _trail(first_id, traversed)
    second_trail = _trail(second_id, traversed)
    swap = first_previous == second_position and first_position == second_previous
    trails_intersect = bool(first_trail & second_trail)
    pure_vacated_origin = (
        first_position == second_previous
        and not swap
        and first_previous not in second_trail
        and second_position not in first_trail
    )
    if pure_vacated_origin and not trails_intersect:
        return False
    endpoint_cross = first_position == second_previous and (
        first_previous in second_trail or second_previous in first_trail
    )
    return swap or trails_intersect or endpoint_cross


def _trail(
    entity_id: EntityID, traversed: dict[Position, set[EntityID]]
) -> set[Position]:
    return {
        position
        for position, entity_ids in traversed.items()
        if entity_id in entity_ids
    }

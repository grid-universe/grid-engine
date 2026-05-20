from itertools import combinations

from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.plugins.overlap.messages import EntityContacted, EntityOverlapped
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.resources import (
    PositionDelta,
    PositionIndex,
    PositionMotion,
)

EntityPair = tuple[EntityID, EntityID]


def detect_overlap_system(world: World) -> None:
    contact_pairs: set[EntityPair] = set()
    index = world.resources.get(PositionIndex).index

    for entity_ids in index.values():
        if len(entity_ids) < 2:
            continue
        for first_id, second_id in combinations(sorted(entity_ids), 2):
            pair = _pair(first_id, second_id)
            contact_pairs.add(pair)
            world.messages.emit(EntityOverlapped(first_id, second_id))
            world.messages.emit(EntityContacted(first_id, second_id))

    motion = world.resources.get(PositionMotion)
    positions = world.components(Position)
    for delta in motion.deltas:
        for other_id in _candidate_ids(delta, motion, index):
            if other_id == delta.entity_id:
                continue
            pair = _pair(delta.entity_id, other_id)
            if pair not in contact_pairs:
                other_delta = motion.by_entity.get(other_id)
                if other_delta is None:
                    other_position = positions.get(other_id)
                    if other_position not in delta.path:
                        continue
                elif not _paths_contact(delta, other_delta):
                    continue
                contact_pairs.add(pair)
                world.messages.emit(EntityContacted(*pair))


def _pair(first_id: EntityID, second_id: EntityID) -> EntityPair:
    return (first_id, second_id) if first_id < second_id else (second_id, first_id)


def _candidate_ids(
    delta: PositionDelta,
    motion: PositionMotion,
    index: dict[Position, list[EntityID]],
) -> set[EntityID]:
    candidate_ids: set[EntityID] = set()
    for position in delta.path:
        candidate_ids.update(index.get(position, ()))
        candidate_ids.update(motion.by_position.get(position, ()))
    candidate_ids.update(motion.by_from_position.get(delta.to_position, ()))
    candidate_ids.update(motion.by_to_position.get(delta.from_position, ()))
    return candidate_ids


def _paths_contact(first: PositionDelta, second: PositionDelta) -> bool:
    first_trail = set(first.path)
    second_trail = set(second.path)
    swap = (
        first.from_position == second.to_position
        and first.to_position == second.from_position
    )
    trails_intersect = bool(first_trail & second_trail)
    pure_vacated_origin = (
        first.to_position == second.from_position
        and not swap
        and first.from_position not in second_trail
        and second.to_position not in first_trail
    )
    if pure_vacated_origin and not trails_intersect:
        return False
    endpoint_cross = first.to_position == second.from_position and (
        first.from_position in second_trail or second.from_position in first_trail
    )
    return swap or trails_intersect or endpoint_cross

from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.plugins.overlap.messages import EntityContacted, EntityOverlapped
from grid_universe.plugins.overlap.systems import detect_overlap_system
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.resources import PositionDelta, PositionMotion
from tests.plugins.helpers import add_entity, make_world, record_position_delta


def test_detect_overlap_system_emits_overlap_and_contact_for_shared_position() -> None:
    world = make_world()
    first_id = add_entity(world, Position(0, 0))
    second_id = add_entity(world, Position(0, 0))

    detect_overlap_system(world)

    assert world.messages.get(EntityOverlapped) == [
        EntityOverlapped(first_id, second_id)
    ]
    assert world.messages.get(EntityContacted) == [EntityContacted(first_id, second_id)]


def test_detect_overlap_system_emits_contact_when_motion_path_touches_entity() -> None:
    world = make_world()
    moving_id = add_entity(world, Position(2, 0))
    stationary_id = add_entity(world, Position(1, 0))
    _record_position_path(
        world,
        moving_id,
        from_position=Position(0, 0),
        to_position=Position(2, 0),
        path=(Position(1, 0), Position(2, 0)),
    )

    detect_overlap_system(world)

    assert world.messages.get(EntityOverlapped) == []
    assert world.messages.get(EntityContacted) == [
        EntityContacted(moving_id, stationary_id)
    ]


def test_detect_overlap_system_emits_contact_for_position_swap() -> None:
    world = make_world()
    first_id = add_entity(world, Position(1, 0))
    second_id = add_entity(world, Position(0, 0))
    record_position_delta(world, first_id, Position(0, 0), Position(1, 0))
    record_position_delta(world, second_id, Position(1, 0), Position(0, 0))

    detect_overlap_system(world)

    assert world.messages.get(EntityOverlapped) == []
    assert world.messages.get(EntityContacted) == [EntityContacted(first_id, second_id)]


def test_detect_overlap_system_ignores_entity_moving_into_vacated_origin() -> None:
    world = make_world()
    first_id = add_entity(world, Position(1, 0))
    second_id = add_entity(world, Position(2, 0))
    record_position_delta(world, first_id, Position(0, 0), Position(1, 0))
    record_position_delta(world, second_id, Position(1, 0), Position(2, 0))

    detect_overlap_system(world)

    assert world.messages.get(EntityOverlapped) == []
    assert world.messages.get(EntityContacted) == []


def _record_position_path(
    world: World,
    entity_id: EntityID,
    *,
    from_position: Position,
    to_position: Position,
    path: tuple[Position, ...],
) -> None:
    motion = world.resources.get(PositionMotion)
    delta = PositionDelta(entity_id, from_position, to_position, path)
    motion.deltas.append(delta)
    motion.by_entity[entity_id] = delta
    for position in path:
        motion.by_position.setdefault(position, set()).add(entity_id)
    motion.by_from_position.setdefault(from_position, set()).add(entity_id)
    motion.by_to_position.setdefault(to_position, set()).add(entity_id)

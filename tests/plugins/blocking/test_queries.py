from grid_universe.plugins.blocking.queries import is_position_blocked_for_entity
from grid_universe.plugins.blocking.resources import OccupancyIndex
from grid_universe.plugins.position.components import Position


def test_is_position_blocked_for_entity_detects_blockers() -> None:
    position = Position(1, 1)
    occupancy = OccupancyIndex(blockers_by_position={position: {2}})

    assert is_position_blocked_for_entity(occupancy, 1, position)
    assert not is_position_blocked_for_entity(occupancy, 1, position, {2})


def test_is_position_blocked_for_entity_checks_body_for_blocking_mover() -> None:
    position = Position(1, 1)
    occupancy = OccupancyIndex(
        bodies_by_position={position: {2}},
        blocking_entity_ids={1},
    )

    assert is_position_blocked_for_entity(occupancy, 1, position)
    assert not is_position_blocked_for_entity(occupancy, 3, position)

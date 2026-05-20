from grid_universe.plugins.blocking.resources import OccupancyIndex
from grid_universe.plugins.position.components import Position


def test_occupancy_index_defaults_to_independent_sets() -> None:
    first = OccupancyIndex()
    second = OccupancyIndex()
    position = Position(1, 2)

    first.blockers_by_position[position] = {1}
    first.bodies_by_position[position] = {2}
    first.blocking_entity_ids.add(1)

    assert first.blockers_by_position == {position: {1}}
    assert first.bodies_by_position == {position: {2}}
    assert first.blocking_entity_ids == {1}
    assert second.blockers_by_position == {}
    assert second.bodies_by_position == {}
    assert second.blocking_entity_ids == set()

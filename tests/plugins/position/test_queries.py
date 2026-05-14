from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.queries import (
    build_position_index,
    entities_with_components_at,
    in_bounds,
)
from grid_universe.plugins.position.resources import GridConfig
from tests.plugins.helpers import add_entity, make_world


class Marker:
    pass


def test_build_position_index_groups_entities_by_position() -> None:
    position = Position(1, 2)

    assert build_position_index({1: position, 2: position}) == {position: [1, 2]}


def test_entities_with_components_at_filters_by_components() -> None:
    world = make_world()
    position = Position(1, 1)
    marker_id = add_entity(world, position, Marker())
    add_entity(world, position)

    assert entities_with_components_at(world, position, Marker) == [marker_id]


def test_in_bounds_checks_grid_extent() -> None:
    grid = GridConfig(width=2, height=3)

    assert in_bounds(grid, Position(1, 2))
    assert not in_bounds(grid, Position(2, 2))
    assert not in_bounds(grid, Position(1, 3))

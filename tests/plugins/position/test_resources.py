from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.resources import (
    GridConfig,
    PositionDelta,
    PositionMotion,
    PositionIndex,
    PositionSnapshot,
)


def test_grid_config_stores_size_and_seed() -> None:
    assert GridConfig(width=3, height=4, seed=9).width == 3
    assert GridConfig(width=3, height=4, seed=9).height == 4
    assert GridConfig(width=3, height=4, seed=9).seed == 9


def test_position_index_resource_defaults_to_independent_indexes() -> None:
    first = PositionIndex()
    second = PositionIndex()

    first.index[Position(1, 1)] = [7]

    assert first.index == {Position(1, 1): [7]}
    assert second.index == {}


def test_position_snapshot_defaults_to_independent_state() -> None:
    first = PositionSnapshot()
    second = PositionSnapshot()

    first.previous[1] = Position(0, 0)

    assert first.previous == {1: Position(0, 0)}
    assert second.previous == {}


def test_position_snapshot_stores_plain_data() -> None:
    snapshot = PositionSnapshot(
        previous={1: Position(0, 0)},
    )

    assert snapshot.previous == {1: Position(0, 0)}


def test_position_motion_defaults_to_independent_state() -> None:
    first = PositionMotion()
    second = PositionMotion()
    delta = PositionDelta(1, Position(0, 0), Position(1, 0), (Position(1, 0),))

    first.deltas.append(delta)
    first.by_entity[1] = delta
    first.by_position[Position(1, 0)] = {1}
    first.by_from_position[Position(0, 0)] = {1}
    first.by_to_position[Position(1, 0)] = {1}

    assert first.deltas == [delta]
    assert first.by_entity == {1: delta}
    assert first.by_position == {Position(1, 0): {1}}
    assert first.by_from_position == {Position(0, 0): {1}}
    assert first.by_to_position == {Position(1, 0): {1}}
    assert second.deltas == []
    assert second.by_entity == {}
    assert second.by_position == {}
    assert second.by_from_position == {}
    assert second.by_to_position == {}

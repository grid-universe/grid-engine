from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.resources import (
    GridConfig,
    PositionHistory,
    PositionIndex,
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


def test_position_history_defaults_to_independent_state() -> None:
    first = PositionHistory()
    second = PositionHistory()

    first.previous[1] = Position(0, 0)
    first.traversed[Position(1, 0)] = {1}

    assert first.previous == {1: Position(0, 0)}
    assert first.traversed == {Position(1, 0): {1}}
    assert second.previous == {}
    assert second.traversed == {}


def test_position_history_stores_plain_data() -> None:
    history = PositionHistory(
        previous={1: Position(0, 0)},
        traversed={Position(1, 0): {1}},
    )

    assert history.previous == {1: Position(0, 0)}
    assert history.traversed == {Position(1, 0): {1}}

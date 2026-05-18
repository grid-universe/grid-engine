from grid_universe.plugins.effect.components import Status
from grid_universe.plugins.effect.resources import PreviousStatuses


def test_previous_statuses_defaults_to_independent_maps() -> None:
    first = PreviousStatuses()
    second = PreviousStatuses()

    first.values[1] = Status({2})

    assert first.values == {1: Status({2})}
    assert second.values == {}

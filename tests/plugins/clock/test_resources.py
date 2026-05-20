from grid_universe.plugins.clock.resources import Clock


def test_clock_defaults_to_first_turn_without_limit() -> None:
    assert Clock().turn == 0
    assert Clock().turn_limit is None

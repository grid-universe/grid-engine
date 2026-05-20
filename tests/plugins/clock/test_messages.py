from grid_universe.plugins.clock.messages import TurnLimitReached


def test_turn_limit_reached_captures_turn() -> None:
    assert TurnLimitReached(3).turn == 3

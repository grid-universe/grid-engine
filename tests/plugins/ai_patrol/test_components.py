from grid_universe.plugins.ai_patrol.components import Patrol


def test_patrol_vectors_match_direction_semantics() -> None:
    assert Patrol("up").vector == (0, -1)
    assert Patrol("down").vector == (0, 1)
    assert Patrol("left").vector == (-1, 0)
    assert Patrol("right").vector == (1, 0)


def test_patrol_reversed_flips_direction_and_preserves_speed() -> None:
    assert Patrol("left", speed=3).reversed() == Patrol("right", speed=3)

from grid_engine.plugins.ai_greedy_chase.components import GreedyChase


def test_greedy_chase_defaults_to_no_target() -> None:
    assert GreedyChase().target is None

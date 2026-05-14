from grid_universe.plugins.score.resources import Score, StepCost


def test_score_defaults_to_zero() -> None:
    assert Score().value == 0


def test_step_cost_defaults_to_zero() -> None:
    assert StepCost().amount == 0

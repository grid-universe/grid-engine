from grid_universe.plugins.movement.resources import (
    MoveBudget,
    ActiveMovementRule,
)


def test_movement_config_defaults_to_cardinal_rule() -> None:
    assert ActiveMovementRule().name == "cardinal"


def test_move_budget_defaults_to_single_move() -> None:
    assert MoveBudget().count == 1

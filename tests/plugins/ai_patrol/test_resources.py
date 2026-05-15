from grid_universe.plugins.ai_patrol.resources import PatrolMove, PatrolMoveState


def test_patrol_move_state_defaults_to_independent_pending_maps() -> None:
    first = PatrolMoveState()
    second = PatrolMoveState()

    first.pending[1] = PatrolMove(remaining_steps=2)

    assert first.pending == {1: PatrolMove(2)}
    assert second.pending == {}

from grid_universe.plugins.objective_unlock.resources import UnlockObjectiveState


def test_unlock_objective_state_defaults_to_enabled() -> None:
    state = UnlockObjectiveState()

    assert state.enabled
    assert not state.satisfied

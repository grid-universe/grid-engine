from grid_universe.plugins.objective_exit.resources import ExitObjectiveState


def test_exit_objective_state_defaults_to_disabled() -> None:
    state = ExitObjectiveState()

    assert not state.enabled
    assert not state.satisfied

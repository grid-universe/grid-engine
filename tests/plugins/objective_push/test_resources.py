from grid_universe.plugins.objective_push.resources import PushObjectiveState


def test_push_objective_state_defaults_to_disabled() -> None:
    state = PushObjectiveState()

    assert not state.enabled
    assert not state.satisfied

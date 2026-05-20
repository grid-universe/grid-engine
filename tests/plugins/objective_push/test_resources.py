from grid_engine.plugins.objective_push.resources import PushObjectiveState


def test_push_objective_state_defaults_to_enabled() -> None:
    state = PushObjectiveState()

    assert state.enabled
    assert not state.satisfied

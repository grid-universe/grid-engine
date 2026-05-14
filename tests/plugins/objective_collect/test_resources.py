from grid_universe.plugins.objective_collect.resources import CollectObjectiveState


def test_collect_objective_state_tracks_completion() -> None:
    state = CollectObjectiveState()

    assert not state.enabled
    assert not state.completed
    assert state.collected_ids == set()

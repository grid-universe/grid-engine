from grid_universe.plugins.objective_collect_exit.resources import (
    CollectExitObjectiveState,
)


def test_collect_exit_objective_state_tracks_collection_progress() -> None:
    state = CollectExitObjectiveState()

    assert not state.enabled
    assert not state.collected
    assert state.collected_ids == set()

from grid_universe.plugins.observation_grid.resources import GridObservation


def test_grid_observation_starts_empty() -> None:
    observation = GridObservation()

    assert observation.width == 0
    assert observation.height == 0
    assert observation.world == {}
    assert observation.grid == []

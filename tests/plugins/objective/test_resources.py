from grid_universe.plugins.objective.resources import Objectives


def test_objectives_resource_starts_empty() -> None:
    assert Objectives().states == {}

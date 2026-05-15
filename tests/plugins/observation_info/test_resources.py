from grid_universe.plugins.observation_info.resources import ObservationInfo


def test_observation_info_resources_start_empty() -> None:
    assert ObservationInfo().world == {}
    assert ObservationInfo().entities == {}

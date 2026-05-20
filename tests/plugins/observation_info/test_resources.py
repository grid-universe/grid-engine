from grid_engine.plugins.observation_info.resources import ObservationInfo


def test_observation_info_resources_start_empty() -> None:
    assert ObservationInfo().world == {}
    assert ObservationInfo().entities == {}

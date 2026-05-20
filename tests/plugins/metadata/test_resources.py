from grid_universe.plugins.metadata.resources import WorldPublishedState


def test_world_published_state_defaults_to_empty_values() -> None:
    assert WorldPublishedState().values == {}

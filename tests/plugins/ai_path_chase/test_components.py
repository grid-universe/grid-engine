from grid_engine.plugins.ai_path_chase.components import PathChase


def test_path_chase_defaults_to_no_target() -> None:
    assert PathChase().target is None

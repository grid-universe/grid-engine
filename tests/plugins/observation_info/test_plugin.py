from grid_universe.core.app import App
from grid_universe.examples.gameplay_levels import build_level_basic_movement
from grid_universe.plugins.observation_info.plugin import ObservationInfoPlugin
from grid_universe.plugins.observation_info.resources import ObservationInfo


def test_observation_info_plugin_registers_finalize_system() -> None:
    app = App()
    app.add_plugin(ObservationInfoPlugin())
    world = build_level_basic_movement()

    app.finalize()
    app.reset(world)

    assert world.resources.get(ObservationInfo).world == {}
    assert world.resources.get(ObservationInfo).entities == {}

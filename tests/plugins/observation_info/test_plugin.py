from grid_engine.core.app import App
from grid_engine.examples.gameplay_worlds import build_basic_movement
from grid_engine.plugins.observation_info.plugin import ObservationInfoPlugin
from grid_engine.plugins.observation_info.resources import ObservationInfo


def test_observation_info_plugin_registers_finalize_system() -> None:
    app = App()
    app.add_plugin(ObservationInfoPlugin())
    world = build_basic_movement()

    app.finalize()
    app.reset(world)

    assert world.resources.get(ObservationInfo).world == {}
    assert world.resources.get(ObservationInfo).entities == {}

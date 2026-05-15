from grid_universe.core.app import App
from grid_universe.plugins.observation_grid.plugin import ObservationGridPlugin
from grid_universe.plugins.observation_image.plugin import ObservationImagePlugin
from grid_universe.plugins.observation_info.plugin import ObservationInfoPlugin
from grid_universe.presets.default import add_default_plugins, add_environment_plugins


def test_default_plugins_do_not_include_source_or_observation_plugins() -> None:
    app = App()

    add_default_plugins(app)

    assert not app.has_plugin(ObservationInfoPlugin)
    assert not app.has_plugin(ObservationGridPlugin)
    assert not app.has_plugin(ObservationImagePlugin)


def test_environment_plugins_include_observations_but_not_source_plugins() -> None:
    app = App()

    add_environment_plugins(app)

    assert app.has_plugin(ObservationInfoPlugin)
    assert app.has_plugin(ObservationGridPlugin)
    assert app.has_plugin(ObservationImagePlugin)

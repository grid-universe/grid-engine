from grid_universe.core.app import App
from grid_universe.plugins.movement_cardinal.plugin import CardinalMovementPlugin
from grid_universe.plugins.movement_wraparound.plugin import WraparoundMovementPlugin
from grid_universe.plugins.observation_grid.plugin import ObservationGridPlugin
from grid_universe.plugins.observation_image.plugin import ObservationImagePlugin
from grid_universe.plugins.observation_info.plugin import ObservationInfoPlugin
from grid_universe.plugins.objective_exit.plugin import ExitObjectivePlugin
from grid_universe.plugins.objective_push.plugin import PushObjectivePlugin
from grid_universe.presets.default import (
    add_default_plugins,
    default_app,
)


def test_default_plugins_do_not_include_source_or_observation_plugins() -> None:
    app = App()

    add_default_plugins(app)

    assert not app.has_plugin(ObservationInfoPlugin)
    assert not app.has_plugin(ObservationGridPlugin)
    assert not app.has_plugin(ObservationImagePlugin)


def test_default_plugins_can_select_grid_observation() -> None:
    app = App()

    add_default_plugins(app, observation="grid")

    assert not app.has_plugin(ObservationInfoPlugin)
    assert app.has_plugin(ObservationGridPlugin)
    assert not app.has_plugin(ObservationImagePlugin)


def test_default_plugins_can_select_image_observation_with_info() -> None:
    app = App()

    add_default_plugins(app, observation="image")

    assert app.has_plugin(ObservationInfoPlugin)
    assert not app.has_plugin(ObservationGridPlugin)
    assert app.has_plugin(ObservationImagePlugin)


def test_default_plugins_select_one_movement_and_objective() -> None:
    app = App()

    add_default_plugins(app, movement="wraparound", objectives=("push",))

    assert app.has_plugin(WraparoundMovementPlugin)
    assert app.has_plugin(PushObjectivePlugin)
    assert not app.has_plugin(CardinalMovementPlugin)
    assert not app.has_plugin(ExitObjectivePlugin)


def test_default_app_cache_includes_observation_selection() -> None:
    grid_app = default_app(observation="grid")
    image_app = default_app(observation="image")

    assert grid_app.has_plugin(ObservationGridPlugin)
    assert not grid_app.has_plugin(ObservationImagePlugin)
    assert image_app.has_plugin(ObservationImagePlugin)
    assert not image_app.has_plugin(ObservationGridPlugin)

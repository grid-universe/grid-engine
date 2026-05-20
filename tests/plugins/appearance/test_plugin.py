from grid_universe.core.app import App
from grid_universe.plugins.appearance.plugin import AppearancePlugin
from grid_universe.plugins.movement.plugin import MovementPlugin


def test_appearance_plugin_depends_on_movement_messages() -> None:
    app = App()

    app.add_plugin(AppearancePlugin())

    assert app.has_plugin(MovementPlugin)

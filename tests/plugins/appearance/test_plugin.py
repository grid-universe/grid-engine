from grid_engine.core.app import App
from grid_engine.plugins.appearance.plugin import AppearancePlugin
from grid_engine.plugins.movement.plugin import MovementPlugin


def test_appearance_plugin_depends_on_movement_messages() -> None:
    app = App()

    app.add_plugin(AppearancePlugin())

    assert app.has_plugin(MovementPlugin)

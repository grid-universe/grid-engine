from grid_engine.core.app import App
from grid_engine.plugins.movement.resources import ActiveMovementRule


def configure_active_movement(app: App, name: str) -> None:
    def configure(rule: ActiveMovementRule) -> None:
        rule.name = name

    app.configure_resource(ActiveMovementRule, configure)


__all__ = ["configure_active_movement"]

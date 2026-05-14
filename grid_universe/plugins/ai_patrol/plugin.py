from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin, PluginType
from grid_universe.core.schedule import Schedule
from grid_universe.plugins.blocking.plugin import BlockingPlugin
from grid_universe.plugins.movement.plugin import MovementPlugin
from grid_universe.plugins.position.plugin import PositionPlugin
from grid_universe.plugins.ai_patrol.systems import (
    patrol_bounce_system,
    patrol_system,
)


@dataclass(frozen=True)
class PatrolAIPlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        BlockingPlugin,
        MovementPlugin,
        PositionPlugin,
    )

    def build(self, app: App) -> None:
        app.add_system(
            "grid.ai_patrol.move",
            patrol_system,
            Schedule.ACTION,
        )
        app.add_system(
            "grid.ai_patrol.bounce",
            patrol_bounce_system,
            Schedule.RESOLVE,
            after={"grid.movement.resolve"},
        )

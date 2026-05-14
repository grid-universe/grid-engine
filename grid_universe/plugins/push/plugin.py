from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin, PluginType
from grid_universe.core.schedule import Schedule
from grid_universe.plugins.blocking.plugin import BlockingPlugin
from grid_universe.plugins.movement.plugin import MovementPlugin
from grid_universe.plugins.position.plugin import PositionPlugin
from grid_universe.plugins.push.systems import collect_push_intents_system


@dataclass(frozen=True)
class PushPlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        BlockingPlugin,
        MovementPlugin,
        PositionPlugin,
    )

    def build(self, app: App) -> None:
        app.add_system(
            "grid.push.collect_intents",
            collect_push_intents_system,
            Schedule.RESOLVE,
            after={"grid.blocking.occupancy_resolve"},
            before={"grid.blocking.block_move_intents", "grid.movement.apply_blocks"},
        )

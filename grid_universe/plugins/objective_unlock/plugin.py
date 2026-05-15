from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin, PluginType
from grid_universe.core.schedule import Schedule
from grid_universe.plugins.doorkey.plugin import DoorKeyPlugin
from grid_universe.plugins.metadata.plugin import MetadataPlugin
from grid_universe.plugins.objective_unlock.resources import UnlockObjectiveState
from grid_universe.plugins.objective_unlock.systems import (
    evaluate_unlock_objective_system,
    publish_state_system,
)
from grid_universe.plugins.terminal.plugin import TerminalPlugin


@dataclass(frozen=True)
class UnlockObjectivePlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        DoorKeyPlugin,
        MetadataPlugin,
        TerminalPlugin,
    )

    def build(self, app: App) -> None:
        app.init_resource(UnlockObjectiveState)
        app.add_system(
            "grid.objective.unlock",
            evaluate_unlock_objective_system,
            Schedule.RESOLVE,
            before={"grid.terminal.apply_intents", "grid.position.snapshot"},
        )
        app.add_system(
            "grid.objective_unlock.publish_state",
            publish_state_system,
            Schedule.FINALIZE,
            after={"grid.metadata.prepare_published_state"},
            before={"grid.metadata.ready"},
        )

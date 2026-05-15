from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin, PluginType
from grid_universe.core.schedule import Schedule
from grid_universe.plugins.metadata.plugin import MetadataPlugin
from grid_universe.plugins.objective_collect.resources import CollectObjectiveState
from grid_universe.plugins.objective_collect.systems import (
    evaluate_collect_objective_system,
    publish_metadata_system,
)
from grid_universe.plugins.pickup.plugin import PickupPlugin
from grid_universe.plugins.terminal.plugin import TerminalPlugin


@dataclass(frozen=True)
class CollectObjectivePlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        MetadataPlugin,
        PickupPlugin,
        TerminalPlugin,
    )

    def build(self, app: App) -> None:
        app.init_resource(CollectObjectiveState)
        app.add_system(
            "grid.objective.collect",
            evaluate_collect_objective_system,
            Schedule.RESOLVE,
            before={"grid.terminal.apply_intents", "grid.position.snapshot"},
        )
        app.add_system(
            "grid.objective_collect.publish_metadata",
            publish_metadata_system,
            Schedule.FINALIZE,
            after={"grid.metadata.prepare_published_state"},
            before={"grid.metadata.ready"},
        )

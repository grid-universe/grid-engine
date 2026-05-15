from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin, PluginType
from grid_universe.core.schedule import Schedule
from grid_universe.plugins.agent.plugin import AgentPlugin
from grid_universe.plugins.metadata.plugin import MetadataPlugin
from grid_universe.plugins.objective_collect_exit.resources import (
    CollectExitObjectiveState,
)
from grid_universe.plugins.objective_collect_exit.systems import (
    evaluate_collect_exit_objective_system,
    publish_state_system,
)
from grid_universe.plugins.overlap.plugin import OverlapPlugin
from grid_universe.plugins.pickup.plugin import PickupPlugin
from grid_universe.plugins.position.plugin import PositionPlugin
from grid_universe.plugins.terminal.plugin import TerminalPlugin


@dataclass(frozen=True)
class CollectExitObjectivePlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        AgentPlugin,
        MetadataPlugin,
        OverlapPlugin,
        PickupPlugin,
        PositionPlugin,
        TerminalPlugin,
    )

    def build(self, app: App) -> None:
        app.init_resource(CollectExitObjectiveState)
        app.add_system(
            "grid.objective_collect_exit.evaluate",
            evaluate_collect_exit_objective_system,
            Schedule.RESOLVE,
            after={"grid.overlap.detect", "grid.position.apply_reactions"},
            before={"grid.terminal.apply_intents", "grid.position.snapshot"},
        )
        app.add_system(
            "grid.objective_collect_exit.publish_state",
            publish_state_system,
            Schedule.FINALIZE,
            after={"grid.metadata.prepare_published_state"},
            before={"grid.metadata.ready"},
        )

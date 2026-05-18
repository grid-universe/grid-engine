from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.plugin import (
    DeclarativePlugin,
    PluginType,
    ResourceType,
)
from grid_universe.core.schedule import Schedule, SystemSpec
from grid_universe.plugins.agent.plugin import AgentPlugin
from grid_universe.plugins.objective.plugin import ObjectivePlugin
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
class CollectExitObjectivePlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        AgentPlugin,
        ObjectivePlugin,
        OverlapPlugin,
        PickupPlugin,
        PositionPlugin,
        TerminalPlugin,
    )

    resources: ClassVar[tuple[ResourceType, ...]] = (CollectExitObjectiveState,)

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.objective_collect_exit.evaluate",
            evaluate_collect_exit_objective_system,
            Schedule.RESOLVE,
            after={"grid.overlap.detect", "grid.position.apply_reactions"},
            before={"grid.terminal.apply_intents", "grid.position.snapshot"},
        ),
        SystemSpec(
            "grid.objective_collect_exit.publish_state",
            publish_state_system,
            Schedule.INIT,
            after={"grid.metadata.prepare_published_state"},
        ),
    )

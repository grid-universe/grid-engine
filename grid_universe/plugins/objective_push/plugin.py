from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.plugin import (
    DeclarativePlugin,
    PluginType,
    ResourceType,
)
from grid_universe.core.schedule import Schedule, SystemSpec
from grid_universe.plugins.objective.plugin import ObjectivePlugin
from grid_universe.plugins.objective_push.resources import PushObjectiveState
from grid_universe.plugins.objective_push.systems import (
    evaluate_push_objective_system,
    publish_state_system,
)
from grid_universe.plugins.position.plugin import PositionPlugin
from grid_universe.plugins.push.plugin import PushPlugin
from grid_universe.plugins.terminal.plugin import TerminalPlugin


@dataclass(frozen=True)
class PushObjectivePlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        ObjectivePlugin,
        PositionPlugin,
        PushPlugin,
        TerminalPlugin,
    )

    resources: ClassVar[tuple[ResourceType, ...]] = (PushObjectiveState,)

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.objective.push",
            evaluate_push_objective_system,
            Schedule.RESOLVE,
            after={"grid.position.apply_reactions"},
            before={"grid.terminal.apply_intents", "grid.position.snapshot"},
        ),
        SystemSpec(
            "grid.objective_push.publish_state",
            publish_state_system,
            Schedule.INIT,
            after={"grid.metadata.prepare_published_state"},
        ),
    )

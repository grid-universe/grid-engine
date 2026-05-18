from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.plugin import (
    DeclarativePlugin,
    PluginType,
    ResourceType,
)
from grid_universe.core.schedule import Schedule, SystemSpec
from grid_universe.plugins.doorkey.plugin import DoorKeyPlugin
from grid_universe.plugins.objective.plugin import ObjectivePlugin
from grid_universe.plugins.objective_unlock.resources import UnlockObjectiveState
from grid_universe.plugins.objective_unlock.systems import (
    evaluate_unlock_objective_system,
    publish_state_system,
)
from grid_universe.plugins.terminal.plugin import TerminalPlugin


@dataclass(frozen=True)
class UnlockObjectivePlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        DoorKeyPlugin,
        ObjectivePlugin,
        TerminalPlugin,
    )

    resources: ClassVar[tuple[ResourceType, ...]] = (UnlockObjectiveState,)

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.objective.unlock",
            evaluate_unlock_objective_system,
            Schedule.RESOLVE,
            before={"grid.terminal.apply_intents", "grid.position.snapshot"},
        ),
        SystemSpec(
            "grid.objective_unlock.publish_state",
            publish_state_system,
            Schedule.INIT,
            after={"grid.metadata.prepare_published_state"},
        ),
    )

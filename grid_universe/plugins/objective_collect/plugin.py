from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.plugin import (
    DeclarativePlugin,
    PluginType,
    ResourceType,
)
from grid_universe.core.schedule import Schedule, SystemSpec
from grid_universe.plugins.objective.plugin import ObjectivePlugin
from grid_universe.plugins.objective_collect.resources import CollectObjectiveState
from grid_universe.plugins.objective_collect.systems import (
    evaluate_collect_objective_system,
    publish_metadata_system,
)
from grid_universe.plugins.pickup.plugin import PickupPlugin
from grid_universe.plugins.terminal.plugin import TerminalPlugin


@dataclass(frozen=True)
class CollectObjectivePlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        ObjectivePlugin,
        PickupPlugin,
        TerminalPlugin,
    )

    resources: ClassVar[tuple[ResourceType, ...]] = (CollectObjectiveState,)

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.objective.collect",
            evaluate_collect_objective_system,
            Schedule.RESOLVE,
            before={"grid.terminal.apply_intents", "grid.position.snapshot"},
        ),
        SystemSpec(
            "grid.objective_collect.publish_metadata",
            publish_metadata_system,
            Schedule.INIT,
            after={"grid.metadata.prepare_published_state"},
        ),
    )

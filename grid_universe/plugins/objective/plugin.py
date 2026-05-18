from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.plugin import DeclarativePlugin, PluginType, ResourceType
from grid_universe.core.schedule import Schedule, SystemSpec
from grid_universe.plugins.metadata.plugin import MetadataPlugin
from grid_universe.plugins.objective.resources import Objectives
from grid_universe.plugins.objective.systems import (
    evaluate_objectives_system,
    publish_objectives_system,
)
from grid_universe.plugins.terminal.plugin import TerminalPlugin


@dataclass(frozen=True)
class ObjectivePlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        MetadataPlugin,
        TerminalPlugin,
    )

    resources: ClassVar[tuple[ResourceType, ...]] = (Objectives,)

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.objective.publish_state",
            publish_objectives_system,
            Schedule.INIT,
            after={"grid.metadata.prepare_published_state"},
        ),
        SystemSpec(
            "grid.objective.evaluate",
            evaluate_objectives_system,
            Schedule.RESOLVE,
            before={"grid.terminal.apply_intents", "grid.position.snapshot"},
        ),
    )

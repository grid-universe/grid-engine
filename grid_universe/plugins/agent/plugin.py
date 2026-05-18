from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.plugin import DeclarativePlugin, PluginType
from grid_universe.core.schedule import Schedule, SystemSpec
from grid_universe.plugins.agent.systems import (
    publish_state_system,
    validate_action_agent_system,
)
from grid_universe.plugins.metadata.plugin import MetadataPlugin
from grid_universe.plugins.position.plugin import PositionPlugin


@dataclass(frozen=True)
class AgentPlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        MetadataPlugin,
        PositionPlugin,
    )

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.action_guard.agent", validate_action_agent_system, Schedule.STEP_START
        ),
        SystemSpec(
            "grid.agent.publish_state",
            publish_state_system,
            Schedule.INIT,
            after={"grid.metadata.prepare_published_state"},
        ),
    )

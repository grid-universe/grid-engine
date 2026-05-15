from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin, PluginType
from grid_universe.core.schedule import Schedule
from grid_universe.plugins.agent.systems import (
    publish_state_system,
    validate_action_agent_system,
)
from grid_universe.plugins.metadata.plugin import MetadataPlugin


@dataclass(frozen=True)
class AgentPlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (MetadataPlugin,)

    def build(self, app: App) -> None:
        app.add_system(
            "grid.action_guard.agent",
            validate_action_agent_system,
            Schedule.STEP_START,
        )
        app.add_system(
            "grid.agent.publish_state",
            publish_state_system,
            Schedule.FINALIZE,
            after={"grid.metadata.prepare_published_state"},
            before={"grid.metadata.ready"},
        )

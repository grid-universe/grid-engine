from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin, PluginType
from grid_universe.core.schedule import Schedule
from grid_universe.plugins.agent.systems import validate_action_agent_system


@dataclass(frozen=True)
class AgentPlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = ()

    def build(self, app: App) -> None:
        app.add_system(
            "grid.action_guard.agent",
            validate_action_agent_system,
            Schedule.STEP_BEGIN,
        )

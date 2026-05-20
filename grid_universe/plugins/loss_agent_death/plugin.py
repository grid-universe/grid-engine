from typing import ClassVar

from grid_universe.core.plugin import DeclarativePlugin, PluginType
from grid_universe.core.schedule import Schedule, SystemSpec
from grid_universe.plugins.agent.plugin import AgentPlugin
from grid_universe.plugins.damage.plugin import DamagePlugin
from grid_universe.plugins.loss_agent_death.systems import (
    guard_dead_agent_system,
    lose_on_agent_death_system,
)
from grid_universe.plugins.terminal.plugin import TerminalPlugin


class AgentDeathLossPlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        AgentPlugin,
        DamagePlugin,
        TerminalPlugin,
    )

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.loss_agent_death.guard_dead_agent",
            guard_dead_agent_system,
            Schedule.STEP_START,
            after={"grid.terminal.guard_step"},
        ),
        SystemSpec(
            "grid.loss_agent_death.apply",
            lose_on_agent_death_system,
            Schedule.RESOLVE,
            after={"grid.damage.apply"},
            before={"grid.terminal.apply_intents"},
        ),
    )

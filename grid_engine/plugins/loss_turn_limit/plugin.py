from typing import ClassVar

from grid_engine.core.plugin import DeclarativePlugin, PluginType
from grid_engine.core.schedule import Schedule, SystemSpec
from grid_engine.plugins.clock.plugin import ClockPlugin
from grid_engine.plugins.loss_turn_limit.systems import lose_on_turn_limit_system
from grid_engine.plugins.terminal.plugin import TerminalPlugin


class TurnLimitLossPlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        ClockPlugin,
        TerminalPlugin,
    )

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.loss_turn_limit.apply",
            lose_on_turn_limit_system,
            Schedule.STEP_END,
            after={"grid.clock.advance"},
        ),
    )

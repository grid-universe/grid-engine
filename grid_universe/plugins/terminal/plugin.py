from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin, PluginType
from grid_universe.core.schedule import Schedule
from grid_universe.plugins.agent.plugin import AgentPlugin
from grid_universe.plugins.clock.plugin import ClockPlugin
from grid_universe.plugins.damage.plugin import DamagePlugin
from grid_universe.plugins.metadata.plugin import MetadataPlugin
from grid_universe.plugins.terminal.systems import (
    apply_terminal_intents_system,
    guard_terminal_step_system,
    lose_on_agent_died_system,
    lose_on_turn_limit_system,
    publish_state_system,
)
from grid_universe.plugins.terminal.resources import TerminalState


@dataclass(frozen=True)
class TerminalPlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        AgentPlugin,
        ClockPlugin,
        DamagePlugin,
        MetadataPlugin,
    )

    def build(self, app: App) -> None:
        app.init_resource(TerminalState)
        app.add_system(
            "grid.action_guard.terminal",
            guard_terminal_step_system,
            Schedule.STEP_START,
        )
        app.add_system(
            "grid.terminal.lose_dead",
            lose_on_agent_died_system,
            Schedule.RESOLVE,
            after={"grid.damage.apply"},
            before={"grid.terminal.apply_intents"},
        )
        app.add_system(
            "grid.terminal.lose_turn_limit",
            lose_on_turn_limit_system,
            Schedule.STEP_END,
            after={"grid.clock.advance"},
            before={"grid.terminal.apply_intents_step_end"},
        )
        app.add_system(
            "grid.terminal.apply_intents",
            apply_terminal_intents_system,
            Schedule.RESOLVE,
            after={"grid.terminal.lose_dead"},
            before={"grid.position.snapshot"},
        )
        app.add_system(
            "grid.terminal.apply_intents_step_end",
            apply_terminal_intents_system,
            Schedule.STEP_END,
        )
        app.add_system(
            "grid.terminal.publish_state",
            publish_state_system,
            Schedule.FINALIZE,
            after={"grid.metadata.prepare_published_state"},
            before={"grid.metadata.ready"},
        )

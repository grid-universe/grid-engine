from typing import ClassVar

from grid_engine.core.plugin import (
    DeclarativePlugin,
    PluginType,
    ResourceType,
)
from grid_engine.core.schedule import Schedule, SystemSpec
from grid_engine.plugins.metadata.plugin import MetadataPlugin
from grid_engine.plugins.movement.plugin import MovementPlugin
from grid_engine.plugins.terminal.systems import (
    apply_terminal_intents_system,
    guard_terminal_step_system,
    publish_state_system,
)
from grid_engine.plugins.terminal.resources import TerminalState


class TerminalPlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        MetadataPlugin,
        MovementPlugin,
    )

    resources: ClassVar[tuple[ResourceType, ...]] = (TerminalState,)

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.terminal.guard_step",
            guard_terminal_step_system,
            Schedule.STEP_START,
        ),
        SystemSpec(
            "grid.terminal.apply_intents",
            apply_terminal_intents_system,
            Schedule.RESOLVE,
            before={"grid.position.snapshot"},
        ),
        SystemSpec(
            "grid.terminal.publish_state",
            publish_state_system,
            Schedule.FINALIZE,
            before={"grid.metadata.ready"},
        ),
    )

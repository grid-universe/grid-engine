from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.plugin import (
    DeclarativePlugin,
    PluginType,
    ResourceType,
    ScheduleRepeat,
)
from grid_universe.core.schedule import Schedule, SystemSpec
from grid_universe.plugins.agent.plugin import AgentPlugin
from grid_universe.plugins.metadata.plugin import MetadataPlugin
from grid_universe.plugins.movement.systems import (
    apply_move_block_intents_system,
    apply_move_bypass_intents_system,
    apply_move_budget_overrides_system,
    has_pending_moves,
    publish_state_system,
    reset_move_resources_system,
    resolve_move_intents_system,
)
from grid_universe.plugins.movement.resources import (
    MoveBlocks,
    MoveBudget,
    MoveBypasses,
    ActiveMovementRule,
)
from grid_universe.plugins.position.plugin import PositionPlugin


@dataclass(frozen=True)
class MovementPlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        AgentPlugin,
        MetadataPlugin,
        PositionPlugin,
    )

    resources: ClassVar[tuple[ResourceType, ...]] = (
        ActiveMovementRule,
        MoveBudget,
        MoveBlocks,
        MoveBypasses,
    )

    repeats: ClassVar[tuple[ScheduleRepeat, ...]] = (
        ScheduleRepeat(
            Schedule.RESOLVE,
            "grid.movement.pending_moves",
            has_pending_moves,
        ),
    )

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.movement.reset_budget", reset_move_resources_system, Schedule.ACTION
        ),
        SystemSpec(
            "grid.movement.apply_budget_overrides",
            apply_move_budget_overrides_system,
            Schedule.ACTION,
            after={"grid.movement.reset_budget"},
        ),
        SystemSpec(
            "grid.movement.apply_bypasses",
            apply_move_bypass_intents_system,
            Schedule.RESOLVE,
            before={"grid.movement.resolve"},
        ),
        SystemSpec(
            "grid.movement.apply_blocks",
            apply_move_block_intents_system,
            Schedule.RESOLVE,
            after={"grid.movement.apply_bypasses"},
            before={"grid.movement.resolve"},
        ),
        SystemSpec(
            "grid.movement.resolve",
            resolve_move_intents_system,
            Schedule.RESOLVE,
            after={"grid.movement.apply_blocks"},
            before={"grid.position.apply_resolve"},
        ),
        SystemSpec(
            "grid.movement.publish_state",
            publish_state_system,
            Schedule.INIT,
            after={"grid.metadata.prepare_published_state"},
        ),
    )

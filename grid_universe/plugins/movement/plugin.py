from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin, PluginType
from grid_universe.core.schedule import Schedule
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
class MovementPlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        AgentPlugin,
        MetadataPlugin,
        PositionPlugin,
    )

    def build(self, app: App) -> None:
        app.init_resource(ActiveMovementRule)
        app.init_resource(MoveBudget)
        app.init_resource(MoveBlocks)
        app.init_resource(MoveBypasses)
        app.repeat_schedule_while(
            Schedule.RESOLVE,
            "grid.movement.pending_moves",
            has_pending_moves,
        )
        app.add_system(
            "grid.movement.reset_budget",
            reset_move_resources_system,
            Schedule.ACTION,
        )
        app.add_system(
            "grid.movement.apply_budget_overrides",
            apply_move_budget_overrides_system,
            Schedule.ACTION,
            after={"grid.movement.reset_budget"},
        )
        app.add_system(
            "grid.movement.apply_bypasses",
            apply_move_bypass_intents_system,
            Schedule.RESOLVE,
            before={"grid.movement.resolve"},
        )
        app.add_system(
            "grid.movement.apply_blocks",
            apply_move_block_intents_system,
            Schedule.RESOLVE,
            after={"grid.movement.apply_bypasses"},
            before={"grid.movement.resolve"},
        )
        app.add_system(
            "grid.movement.resolve",
            resolve_move_intents_system,
            Schedule.RESOLVE,
            after={"grid.movement.apply_blocks"},
            before={"grid.position.apply_resolve"},
        )
        app.add_system(
            "grid.movement.publish_state",
            publish_state_system,
            Schedule.FINALIZE,
            after={"grid.metadata.prepare_published_state"},
            before={"grid.metadata.ready"},
        )

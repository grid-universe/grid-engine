from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.plugin import (
    DeclarativePlugin,
    PluginType,
    ResourceType,
)
from grid_universe.core.schedule import Schedule, SystemSpec
from grid_universe.plugins.ai_patrol.resources import PatrolMoveState
from grid_universe.plugins.blocking.plugin import BlockingPlugin
from grid_universe.plugins.movement.plugin import MovementPlugin
from grid_universe.plugins.position.plugin import PositionPlugin
from grid_universe.plugins.ai_patrol.systems import (
    continue_patrol_moves_system,
    bounce_blocked_patrols_system,
    start_patrol_moves_system,
)


@dataclass(frozen=True)
class PatrolAIPlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        BlockingPlugin,
        MovementPlugin,
        PositionPlugin,
    )

    resources: ClassVar[tuple[ResourceType, ...]] = (PatrolMoveState,)

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.ai_patrol.start_moves", start_patrol_moves_system, Schedule.ACTION
        ),
        SystemSpec(
            "grid.ai_patrol.continue_moves",
            continue_patrol_moves_system,
            Schedule.RESOLVE,
            after={"grid.movement.resolve"},
        ),
        SystemSpec(
            "grid.ai_patrol.bounce_blocked",
            bounce_blocked_patrols_system,
            Schedule.RESOLVE,
            after={"grid.movement.resolve"},
        ),
    )

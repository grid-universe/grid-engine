from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.plugin import (
    DeclarativePlugin,
    PluginType,
    ResourceType,
)
from grid_universe.core.schedule import Schedule, SystemSpec
from grid_universe.plugins.movement.plugin import MovementPlugin
from grid_universe.plugins.movement_cardinal.resources import CardinalMoveState
from grid_universe.plugins.movement_cardinal.systems import (
    continue_cardinal_moves_system,
    start_cardinal_moves_system,
)
from grid_universe.plugins.position.plugin import PositionPlugin


@dataclass(frozen=True)
class CardinalMovementPlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        MovementPlugin,
        PositionPlugin,
    )

    resources: ClassVar[tuple[ResourceType, ...]] = (CardinalMoveState,)

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.movement_cardinal.start_moves",
            start_cardinal_moves_system,
            Schedule.ACTION,
            after={"grid.movement.apply_budget_overrides"},
        ),
        SystemSpec(
            "grid.movement_cardinal.continue_moves",
            continue_cardinal_moves_system,
            Schedule.RESOLVE,
            after={"grid.position.snapshot"},
        ),
    )

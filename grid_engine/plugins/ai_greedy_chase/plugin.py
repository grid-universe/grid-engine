from typing import ClassVar

from grid_engine.core.plugin import DeclarativePlugin, PluginType
from grid_engine.core.schedule import Schedule, SystemSpec
from grid_engine.plugins.movement.plugin import MovementPlugin
from grid_engine.plugins.position.plugin import PositionPlugin
from grid_engine.plugins.ai_greedy_chase.systems import greedy_chase_system


class GreedyChaseAIPlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        MovementPlugin,
        PositionPlugin,
    )

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec("grid.ai_greedy_chase.move", greedy_chase_system, Schedule.ACTION),
    )

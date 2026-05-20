from typing import ClassVar

from grid_engine.core.plugin import (
    DeclarativePlugin,
    PluginType,
    ResourceType,
)
from grid_engine.core.schedule import Schedule, SystemSpec
from grid_engine.plugins.agent.plugin import AgentPlugin
from grid_engine.plugins.clock.plugin import ClockPlugin
from grid_engine.plugins.metadata.plugin import MetadataPlugin
from grid_engine.plugins.pickup.plugin import PickupPlugin
from grid_engine.plugins.position.plugin import PositionPlugin
from grid_engine.plugins.score.systems import (
    collected_reward_system,
    publish_reward_metadata_system,
    publish_state_system,
    tile_cost_system,
    tile_reward_system,
)
from grid_engine.plugins.score.resources import Score, StepCost
from grid_engine.plugins.terminal.plugin import TerminalPlugin


class ScorePlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        AgentPlugin,
        ClockPlugin,
        MetadataPlugin,
        PositionPlugin,
        TerminalPlugin,
    )

    resources: ClassVar[tuple[ResourceType, ...]] = (Score, StepCost)

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.score.tile_reward",
            tile_reward_system,
            Schedule.RESOLVE,
            after={"grid.position.apply_reactions"},
            before={"grid.terminal.apply_intents", "grid.position.snapshot"},
        ),
        SystemSpec(
            "grid.score.tile_cost",
            tile_cost_system,
            Schedule.STEP_END,
            before={"grid.clock.advance"},
        ),
        SystemSpec(
            "grid.score.publish_reward_metadata",
            publish_reward_metadata_system,
            Schedule.INIT,
            after={"grid.metadata.prepare_published_state"},
        ),
        SystemSpec(
            "grid.score.publish_state",
            publish_state_system,
            Schedule.FINALIZE,
            before={"grid.metadata.ready"},
        ),
    )


class PickupRewardPlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        PickupPlugin,
        ScorePlugin,
    )

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.score.collected_reward",
            collected_reward_system,
            Schedule.ACTION,
            after={"grid.pickup.collect"},
        ),
    )

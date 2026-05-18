from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin, PluginType
from grid_universe.core.schedule import Schedule
from grid_universe.plugins.agent.plugin import AgentPlugin
from grid_universe.plugins.clock.plugin import ClockPlugin
from grid_universe.plugins.metadata.plugin import MetadataPlugin
from grid_universe.plugins.pickup.plugin import PickupPlugin
from grid_universe.plugins.position.plugin import PositionPlugin
from grid_universe.plugins.score.systems import (
    collected_reward_system,
    publish_reward_metadata_system,
    publish_state_system,
    tile_cost_system,
    tile_reward_system,
)
from grid_universe.plugins.score.resources import Score, StepCost
from grid_universe.plugins.terminal.plugin import TerminalPlugin


@dataclass(frozen=True)
class ScorePlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        AgentPlugin,
        ClockPlugin,
        MetadataPlugin,
        PickupPlugin,
        PositionPlugin,
        TerminalPlugin,
    )

    def build(self, app: App) -> None:
        app.init_resource(Score)
        app.init_resource(StepCost)
        app.add_system(
            "grid.score.tile_reward",
            tile_reward_system,
            Schedule.RESOLVE,
            after={"grid.position.apply_reactions"},
            before={"grid.terminal.apply_intents", "grid.position.snapshot"},
        )
        app.add_system(
            "grid.score.collected_reward",
            collected_reward_system,
            Schedule.ACTION,
            after={"grid.pickup.collect"},
        )
        app.add_system(
            "grid.score.tile_cost",
            tile_cost_system,
            Schedule.STEP_END,
            before={"grid.clock.advance"},
        )
        app.add_system(
            "grid.score.publish_reward_metadata",
            publish_reward_metadata_system,
            Schedule.INIT,
            after={"grid.metadata.prepare_published_state"},
        )
        app.add_system(
            "grid.score.publish_state",
            publish_state_system,
            Schedule.FINALIZE,
            before={"grid.metadata.ready"},
        )

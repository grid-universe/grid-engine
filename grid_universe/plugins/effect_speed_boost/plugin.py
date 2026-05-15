from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin, PluginType
from grid_universe.core.schedule import Schedule
from grid_universe.plugins.effect_speed_boost.systems import (
    collect_speed_boost_powerups_system,
    publish_metadata_system,
    speed_boost_budget_system,
)
from grid_universe.plugins.lifecycle.plugin import LifecyclePlugin
from grid_universe.plugins.metadata.plugin import MetadataPlugin
from grid_universe.plugins.movement.plugin import MovementPlugin
from grid_universe.plugins.pickup.plugin import PickupPlugin
from grid_universe.plugins.status.plugin import StatusPlugin


@dataclass(frozen=True)
class SpeedBoostPlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        MovementPlugin,
        LifecyclePlugin,
        MetadataPlugin,
        PickupPlugin,
        StatusPlugin,
    )

    def build(self, app: App) -> None:
        app.add_system(
            "grid.effect.speed_boost.collect",
            collect_speed_boost_powerups_system,
            Schedule.ACTION,
            after={"grid.pickup.collect"},
        )
        app.add_system(
            "grid.effect.speed_boost.budget",
            speed_boost_budget_system,
            Schedule.ACTION,
            after={"grid.movement.reset_budget"},
            before={"grid.movement.apply_budget_overrides"},
        )
        app.add_system(
            "grid.effect.speed_boost.publish_metadata",
            publish_metadata_system,
            Schedule.FINALIZE,
            after={"grid.metadata.prepare_published_state"},
            before={"grid.metadata.ready"},
        )

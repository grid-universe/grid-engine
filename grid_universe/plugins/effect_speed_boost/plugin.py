from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.plugin import DeclarativePlugin, PluginType
from grid_universe.core.schedule import Schedule, SystemSpec
from grid_universe.plugins.agent.plugin import AgentPlugin
from grid_universe.plugins.effect_speed_boost.systems import (
    collect_speed_boost_powerups_system,
    publish_metadata_system,
    speed_boost_budget_system,
)
from grid_universe.plugins.lifecycle.plugin import LifecyclePlugin
from grid_universe.plugins.metadata.plugin import MetadataPlugin
from grid_universe.plugins.movement.plugin import MovementPlugin
from grid_universe.plugins.pickup.plugin import PickupPlugin
from grid_universe.plugins.effect.plugin import EffectPlugin


@dataclass(frozen=True)
class SpeedBoostPlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        AgentPlugin,
        MovementPlugin,
        LifecyclePlugin,
        MetadataPlugin,
        PickupPlugin,
        EffectPlugin,
    )

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.effect.speed_boost.collect",
            collect_speed_boost_powerups_system,
            Schedule.ACTION,
            after={"grid.pickup.collect"},
            before={"grid.effect.grant"},
        ),
        SystemSpec(
            "grid.effect.speed_boost.budget",
            speed_boost_budget_system,
            Schedule.ACTION,
            after={"grid.movement.reset_budget"},
            before={"grid.movement.apply_budget_overrides"},
        ),
        SystemSpec(
            "grid.effect.speed_boost.publish_metadata",
            publish_metadata_system,
            Schedule.FINALIZE,
            before={"grid.metadata.ready"},
        ),
    )

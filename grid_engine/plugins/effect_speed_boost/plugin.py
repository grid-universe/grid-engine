from typing import ClassVar

from grid_engine.core.plugin import DeclarativePlugin, PluginType
from grid_engine.core.schedule import Schedule, SystemSpec
from grid_engine.plugins.agent.plugin import AgentPlugin
from grid_engine.plugins.effect_speed_boost.systems import (
    collect_speed_boost_powerups_system,
    publish_metadata_system,
    speed_boost_budget_system,
)
from grid_engine.plugins.lifecycle.plugin import LifecyclePlugin
from grid_engine.plugins.metadata.plugin import MetadataPlugin
from grid_engine.plugins.movement.plugin import MovementPlugin
from grid_engine.plugins.pickup.plugin import PickupPlugin
from grid_engine.plugins.effect.plugin import EffectPlugin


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

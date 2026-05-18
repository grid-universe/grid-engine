from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.plugin import DeclarativePlugin, PluginType
from grid_universe.core.schedule import Schedule, SystemSpec
from grid_universe.plugins.blocking.plugin import BlockingPlugin
from grid_universe.plugins.damage.plugin import DamagePlugin
from grid_universe.plugins.effect_phasing.systems import (
    collect_phasing_powerups_system,
    phase_damage_intents_system,
    phase_move_intents_system,
    publish_metadata_system,
)
from grid_universe.plugins.lifecycle.plugin import LifecyclePlugin
from grid_universe.plugins.metadata.plugin import MetadataPlugin
from grid_universe.plugins.movement.plugin import MovementPlugin
from grid_universe.plugins.pickup.plugin import PickupPlugin
from grid_universe.plugins.effect.plugin import EffectPlugin


@dataclass(frozen=True)
class PhasingPlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        BlockingPlugin,
        DamagePlugin,
        LifecyclePlugin,
        MetadataPlugin,
        MovementPlugin,
        PickupPlugin,
        EffectPlugin,
    )

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.effect.phasing.collect",
            collect_phasing_powerups_system,
            Schedule.ACTION,
            after={"grid.pickup.collect"},
            before={"grid.effect.grant"},
        ),
        SystemSpec(
            "grid.effect.phasing.bypass_moves",
            phase_move_intents_system,
            Schedule.RESOLVE,
            before={"grid.movement.apply_bypasses"},
        ),
        SystemSpec(
            "grid.effect.phasing.mitigate_damage",
            phase_damage_intents_system,
            Schedule.RESOLVE,
            after={"grid.damage.collect_intents"},
            before={"grid.damage.collect_mitigations"},
        ),
        SystemSpec(
            "grid.effect.phasing.publish_metadata",
            publish_metadata_system,
            Schedule.FINALIZE,
            before={"grid.metadata.ready"},
        ),
    )

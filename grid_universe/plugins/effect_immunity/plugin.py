from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.plugin import DeclarativePlugin, PluginType
from grid_universe.core.schedule import Schedule, SystemSpec
from grid_universe.plugins.damage.plugin import DamagePlugin
from grid_universe.plugins.effect_immunity.systems import (
    collect_immunity_powerups_system,
    mitigate_immune_damage_system,
    publish_metadata_system,
)
from grid_universe.plugins.lifecycle.plugin import LifecyclePlugin
from grid_universe.plugins.metadata.plugin import MetadataPlugin
from grid_universe.plugins.pickup.plugin import PickupPlugin
from grid_universe.plugins.effect.plugin import EffectPlugin


@dataclass(frozen=True)
class ImmunityPlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        DamagePlugin,
        LifecyclePlugin,
        MetadataPlugin,
        PickupPlugin,
        EffectPlugin,
    )

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.effect.immunity.collect",
            collect_immunity_powerups_system,
            Schedule.ACTION,
            after={"grid.pickup.collect"},
            before={"grid.effect.grant"},
        ),
        SystemSpec(
            "grid.effect.immunity.mitigate_damage",
            mitigate_immune_damage_system,
            Schedule.RESOLVE,
            after={"grid.damage.collect_intents"},
            before={"grid.damage.collect_mitigations"},
        ),
        SystemSpec(
            "grid.effect.immunity.publish_metadata",
            publish_metadata_system,
            Schedule.FINALIZE,
            before={"grid.metadata.ready"},
        ),
    )

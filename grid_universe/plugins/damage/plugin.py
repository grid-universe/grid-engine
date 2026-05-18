from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.plugin import (
    DeclarativePlugin,
    PluginType,
    ResourceType,
)
from grid_universe.core.schedule import Schedule, SystemSpec
from grid_universe.plugins.damage.systems import (
    apply_damage_intents_system,
    collect_damage_mitigation_intents_system,
    collect_damage_intents_system,
    publish_metadata_system,
    prepare_damage_system,
)
from grid_universe.plugins.damage.resources import DamageHitPairs, DamageMitigationPairs
from grid_universe.plugins.metadata.plugin import MetadataPlugin
from grid_universe.plugins.overlap.plugin import OverlapPlugin


@dataclass(frozen=True)
class DamagePlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (MetadataPlugin, OverlapPlugin)

    resources: ClassVar[tuple[ResourceType, ...]] = (
        DamageHitPairs,
        DamageMitigationPairs,
    )

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec("grid.damage.prepare", prepare_damage_system, Schedule.STEP_START),
        SystemSpec(
            "grid.damage.collect_intents",
            collect_damage_intents_system,
            Schedule.RESOLVE,
            after={"grid.overlap.detect"},
        ),
        SystemSpec(
            "grid.damage.collect_mitigations",
            collect_damage_mitigation_intents_system,
            Schedule.RESOLVE,
            after={"grid.damage.collect_intents"},
            before={"grid.damage.apply"},
        ),
        SystemSpec(
            "grid.damage.apply",
            apply_damage_intents_system,
            Schedule.RESOLVE,
            after={"grid.damage.collect_mitigations"},
            before={"grid.position.apply_reactions", "grid.position.snapshot"},
        ),
        SystemSpec(
            "grid.damage.publish_metadata",
            publish_metadata_system,
            Schedule.FINALIZE,
            before={"grid.metadata.ready"},
        ),
    )

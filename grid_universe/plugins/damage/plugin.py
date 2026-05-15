from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin, PluginType
from grid_universe.core.schedule import Schedule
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
class DamagePlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (MetadataPlugin, OverlapPlugin)

    def build(self, app: App) -> None:
        app.init_resource(DamageHitPairs)
        app.init_resource(DamageMitigationPairs)
        app.add_system(
            "grid.damage.prepare", prepare_damage_system, Schedule.STEP_START
        )
        app.add_system(
            "grid.damage.collect_intents",
            collect_damage_intents_system,
            Schedule.RESOLVE,
            after={"grid.overlap.detect"},
        )
        app.add_system(
            "grid.damage.collect_mitigations",
            collect_damage_mitigation_intents_system,
            Schedule.RESOLVE,
            after={"grid.damage.collect_intents"},
            before={"grid.damage.apply"},
        )
        app.add_system(
            "grid.damage.apply",
            apply_damage_intents_system,
            Schedule.RESOLVE,
            after={"grid.damage.collect_mitigations"},
            before={"grid.position.apply_reactions", "grid.position.snapshot"},
        )
        app.add_system(
            "grid.damage.publish_metadata",
            publish_metadata_system,
            Schedule.FINALIZE,
            after={"grid.metadata.prepare_published_state"},
            before={"grid.metadata.ready"},
        )

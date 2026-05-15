from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin, PluginType
from grid_universe.core.schedule import Schedule
from grid_universe.plugins.damage.plugin import DamagePlugin
from grid_universe.plugins.effect_immunity.systems import (
    collect_immunity_powerups_system,
    mitigate_immune_damage_system,
    publish_metadata_system,
)
from grid_universe.plugins.lifecycle.plugin import LifecyclePlugin
from grid_universe.plugins.metadata.plugin import MetadataPlugin
from grid_universe.plugins.pickup.plugin import PickupPlugin
from grid_universe.plugins.status.plugin import StatusPlugin


@dataclass(frozen=True)
class ImmunityPlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        DamagePlugin,
        LifecyclePlugin,
        MetadataPlugin,
        PickupPlugin,
        StatusPlugin,
    )

    def build(self, app: App) -> None:
        app.add_system(
            "grid.effect.immunity.collect",
            collect_immunity_powerups_system,
            Schedule.ACTION,
            after={"grid.pickup.collect"},
        )
        app.add_system(
            "grid.effect.immunity.mitigate_damage",
            mitigate_immune_damage_system,
            Schedule.RESOLVE,
            after={"grid.damage.collect_intents"},
            before={"grid.damage.collect_mitigations"},
        )
        app.add_system(
            "grid.effect.immunity.publish_metadata",
            publish_metadata_system,
            Schedule.FINALIZE,
            after={"grid.metadata.prepare_published_state"},
            before={"grid.metadata.ready"},
        )

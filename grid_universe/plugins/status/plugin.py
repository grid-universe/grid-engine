from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin, PluginType
from grid_universe.core.schedule import Schedule
from grid_universe.plugins.lifecycle.plugin import LifecyclePlugin
from grid_universe.plugins.metadata.plugin import MetadataPlugin
from grid_universe.plugins.pickup.plugin import PickupPlugin
from grid_universe.plugins.status.systems import (
    apply_status_effect_uses_system,
    grant_status_effects_system,
    prepare_status_effect_uses_system,
    publish_state_system,
    snapshot_status_system,
    status_cleanup_system,
    status_tick_system,
)
from grid_universe.plugins.status.resources import (
    PreviousStatuses,
    StatusEffectUses,
)


@dataclass(frozen=True)
class StatusPlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        LifecyclePlugin,
        MetadataPlugin,
        PickupPlugin,
    )

    def build(self, app: App) -> None:
        app.init_resource(PreviousStatuses)
        app.init_resource(StatusEffectUses)
        app.add_system(
            "grid.status.prepare_uses",
            prepare_status_effect_uses_system,
            Schedule.STEP_START,
        )
        app.add_system(
            "grid.status.snapshot", snapshot_status_system, Schedule.STEP_START
        )
        app.add_system(
            "grid.status.grant",
            grant_status_effects_system,
            Schedule.ACTION,
            after={"grid.pickup.collect"},
        )
        app.add_system("grid.status.tick", status_tick_system, Schedule.STEP_END)
        app.add_system(
            "grid.status.apply_uses",
            apply_status_effect_uses_system,
            Schedule.CLEANUP,
            before={"grid.status.cleanup"},
        )
        app.add_system(
            "grid.status.cleanup",
            status_cleanup_system,
            Schedule.CLEANUP,
            before={"grid.lifecycle.remove"},
        )
        app.add_system(
            "grid.status.publish_state",
            publish_state_system,
            Schedule.FINALIZE,
            after={"grid.metadata.prepare_published_state"},
            before={"grid.metadata.ready"},
        )

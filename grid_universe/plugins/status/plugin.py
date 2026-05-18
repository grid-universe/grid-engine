from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.plugin import (
    DeclarativePlugin,
    PluginType,
    ResourceType,
)
from grid_universe.core.schedule import Schedule, SystemSpec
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
class StatusPlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        LifecyclePlugin,
        MetadataPlugin,
        PickupPlugin,
    )

    resources: ClassVar[tuple[ResourceType, ...]] = (
        PreviousStatuses,
        StatusEffectUses,
    )

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.status.prepare_uses",
            prepare_status_effect_uses_system,
            Schedule.STEP_START,
        ),
        SystemSpec("grid.status.snapshot", snapshot_status_system, Schedule.STEP_START),
        SystemSpec(
            "grid.status.grant",
            grant_status_effects_system,
            Schedule.ACTION,
            after={"grid.pickup.collect"},
        ),
        SystemSpec("grid.status.tick", status_tick_system, Schedule.STEP_END),
        SystemSpec(
            "grid.status.apply_uses",
            apply_status_effect_uses_system,
            Schedule.CLEANUP,
            before={"grid.status.cleanup"},
        ),
        SystemSpec(
            "grid.status.cleanup",
            status_cleanup_system,
            Schedule.CLEANUP,
            before={"grid.lifecycle.remove"},
        ),
        SystemSpec(
            "grid.status.publish_state",
            publish_state_system,
            Schedule.FINALIZE,
            before={"grid.metadata.ready"},
        ),
    )

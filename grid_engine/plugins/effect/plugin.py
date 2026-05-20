from typing import ClassVar

from grid_engine.core.plugin import (
    DeclarativePlugin,
    PluginType,
    ResourceType,
)
from grid_engine.core.schedule import Schedule, SystemSpec
from grid_engine.plugins.lifecycle.plugin import LifecyclePlugin
from grid_engine.plugins.metadata.plugin import MetadataPlugin
from grid_engine.plugins.pickup.plugin import PickupPlugin
from grid_engine.plugins.effect.systems import (
    apply_effect_uses_system,
    grant_effects_system,
    prepare_effect_uses_system,
    publish_state_system,
    snapshot_status_system,
    effect_cleanup_system,
    effect_tick_system,
)
from grid_engine.plugins.effect.resources import (
    PreviousStatuses,
    EffectUses,
)


class EffectPlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        LifecyclePlugin,
        MetadataPlugin,
        PickupPlugin,
    )

    resources: ClassVar[tuple[ResourceType, ...]] = (
        PreviousStatuses,
        EffectUses,
    )

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.effect.prepare_uses",
            prepare_effect_uses_system,
            Schedule.STEP_START,
        ),
        SystemSpec("grid.effect.snapshot", snapshot_status_system, Schedule.STEP_START),
        SystemSpec(
            "grid.effect.grant",
            grant_effects_system,
            Schedule.ACTION,
            after={"grid.pickup.collect"},
        ),
        SystemSpec("grid.effect.tick", effect_tick_system, Schedule.STEP_END),
        SystemSpec(
            "grid.effect.apply_uses",
            apply_effect_uses_system,
            Schedule.CLEANUP,
            before={"grid.effect.cleanup"},
        ),
        SystemSpec(
            "grid.effect.cleanup",
            effect_cleanup_system,
            Schedule.CLEANUP,
            before={"grid.lifecycle.remove"},
        ),
        SystemSpec(
            "grid.effect.publish_state",
            publish_state_system,
            Schedule.FINALIZE,
            before={"grid.metadata.ready"},
        ),
    )

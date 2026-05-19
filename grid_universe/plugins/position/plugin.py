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
from grid_universe.plugins.position.systems import (
    apply_position_action_intents_system,
    apply_position_resolve_intents_system,
    initialize_position_system,
    prepare_position_system,
    publish_state_system,
    remove_positions_for_removed_entities_system,
    snapshot_position_system,
)
from grid_universe.plugins.position.resources import (
    PositionIndex,
    PositionMotion,
    PositionSnapshot,
)


@dataclass(frozen=True)
class PositionPlugin(DeclarativePlugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (
        LifecyclePlugin,
        MetadataPlugin,
    )

    resources: ClassVar[tuple[ResourceType, ...]] = (
        PositionIndex,
        PositionSnapshot,
        PositionMotion,
    )

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec("grid.position.init", initialize_position_system, Schedule.INIT),
        SystemSpec(
            "grid.position.prepare", prepare_position_system, Schedule.STEP_START
        ),
        SystemSpec(
            "grid.position.apply_action",
            apply_position_action_intents_system,
            Schedule.ACTION,
        ),
        SystemSpec(
            "grid.position.apply_resolve",
            apply_position_resolve_intents_system,
            Schedule.RESOLVE,
        ),
        SystemSpec(
            "grid.position.apply_reactions",
            apply_position_resolve_intents_system,
            Schedule.RESOLVE,
            after={"grid.position.apply_resolve"},
            before={"grid.position.snapshot"},
        ),
        SystemSpec(
            "grid.position.snapshot",
            snapshot_position_system,
            Schedule.RESOLVE,
            after={"grid.position.apply_reactions"},
        ),
        SystemSpec(
            "grid.position.publish_state",
            publish_state_system,
            Schedule.INIT,
            after={"grid.metadata.prepare_published_state"},
        ),
        SystemSpec(
            "grid.position.remove_entities",
            remove_positions_for_removed_entities_system,
            Schedule.CLEANUP,
            before={"grid.lifecycle.remove"},
        ),
    )

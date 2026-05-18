from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.plugin import (
    DeclarativePlugin,
    ResourceType,
)
from grid_universe.core.schedule import Schedule, SystemSpec
from grid_universe.plugins.metadata.resources import WorldPublishedState
from grid_universe.plugins.metadata.systems import (
    metadata_ready_system,
    prepare_published_state_system,
)


@dataclass(frozen=True)
class MetadataPlugin(DeclarativePlugin):
    resources: ClassVar[tuple[ResourceType, ...]] = (WorldPublishedState,)

    systems: ClassVar[tuple[SystemSpec, ...]] = (
        SystemSpec(
            "grid.metadata.prepare_published_state",
            prepare_published_state_system,
            Schedule.INIT,
        ),
        SystemSpec("grid.metadata.ready", metadata_ready_system, Schedule.FINALIZE),
    )

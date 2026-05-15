from dataclasses import dataclass

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin
from grid_universe.core.schedule import Schedule
from grid_universe.plugins.metadata.resources import WorldPublishedState
from grid_universe.plugins.metadata.systems import (
    metadata_ready_system,
    prepare_published_state_system,
)


@dataclass(frozen=True)
class MetadataPlugin(Plugin):
    def build(self, app: App) -> None:
        app.init_resource(WorldPublishedState)
        app.add_system(
            "grid.metadata.prepare_published_state",
            prepare_published_state_system,
            Schedule.FINALIZE,
            before={"grid.metadata.ready"},
        )
        app.add_system(
            "grid.metadata.ready",
            metadata_ready_system,
            Schedule.FINALIZE,
            after={"grid.metadata.prepare_published_state"},
        )

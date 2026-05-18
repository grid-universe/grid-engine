from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin, PluginType
from grid_universe.core.schedule import Schedule
from grid_universe.plugins.metadata.plugin import MetadataPlugin
from grid_universe.plugins.position.systems import (
    apply_position_intents_system,
    initialize_position_system,
    prepare_position_system,
    publish_state_system,
    snapshot_position_system,
)
from grid_universe.plugins.position.resources import (
    PositionIndex,
    PositionMotion,
    PositionSnapshot,
)


@dataclass(frozen=True)
class PositionPlugin(Plugin):
    dependencies: ClassVar[tuple[PluginType, ...]] = (MetadataPlugin,)

    def build(self, app: App) -> None:
        app.init_resource(PositionIndex)
        app.init_resource(PositionSnapshot)
        app.init_resource(PositionMotion)
        app.add_system(
            "grid.position.init",
            initialize_position_system,
            Schedule.INIT,
        )
        app.add_system(
            "grid.position.prepare",
            prepare_position_system,
            Schedule.STEP_START,
        )
        app.add_system(
            "grid.position.apply_action",
            apply_position_intents_system,
            Schedule.ACTION,
        )
        app.add_system(
            "grid.position.apply_resolve",
            apply_position_intents_system,
            Schedule.RESOLVE,
        )
        app.add_system(
            "grid.position.apply_reactions",
            apply_position_intents_system,
            Schedule.RESOLVE,
            after={"grid.position.apply_resolve"},
            before={"grid.position.snapshot"},
        )
        app.add_system(
            "grid.position.snapshot",
            snapshot_position_system,
            Schedule.RESOLVE,
            after={"grid.position.apply_reactions"},
        )
        app.add_system(
            "grid.position.publish_state",
            publish_state_system,
            Schedule.FINALIZE,
            after={"grid.metadata.prepare_published_state"},
            before={"grid.metadata.ready"},
        )

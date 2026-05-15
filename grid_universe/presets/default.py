from functools import lru_cache

from grid_universe.core.app import App
from grid_universe.plugins.agent.plugin import AgentPlugin
from grid_universe.plugins.ai_greedy_chase.plugin import GreedyChaseAIPlugin
from grid_universe.plugins.ai_patrol.plugin import PatrolAIPlugin
from grid_universe.plugins.ai_path_chase.plugin import PathChaseAIPlugin
from grid_universe.plugins.blocking.plugin import BlockingPlugin
from grid_universe.plugins.clock.plugin import ClockPlugin
from grid_universe.plugins.damage.plugin import DamagePlugin
from grid_universe.plugins.doorkey.plugin import DoorKeyPlugin
from grid_universe.plugins.effect_immunity.plugin import ImmunityPlugin
from grid_universe.plugins.effect_phasing.plugin import PhasingPlugin
from grid_universe.plugins.effect_speed_boost.plugin import SpeedBoostPlugin
from grid_universe.plugins.inventory.plugin import InventoryPlugin
from grid_universe.plugins.lifecycle.plugin import LifecyclePlugin
from grid_universe.plugins.movement.plugin import MovementPlugin
from grid_universe.plugins.movement_cardinal.plugin import CardinalMovementPlugin
from grid_universe.plugins.movement_gravity.plugin import GravityMovementPlugin
from grid_universe.plugins.movement_mirror.plugin import MirrorMovementPlugin
from grid_universe.plugins.movement_slippery.plugin import SlipperyMovementPlugin
from grid_universe.plugins.movement_windy.plugin import WindyMovementPlugin
from grid_universe.plugins.movement_wraparound.plugin import WraparoundMovementPlugin
from grid_universe.plugins.observation_grid.plugin import ObservationGridPlugin
from grid_universe.plugins.observation_image.plugin import ObservationImagePlugin
from grid_universe.plugins.observation_info.plugin import ObservationInfoPlugin
from grid_universe.plugins.objective_collect.plugin import CollectObjectivePlugin
from grid_universe.plugins.objective_collect_exit.plugin import (
    CollectExitObjectivePlugin,
)
from grid_universe.plugins.objective_exit.plugin import ExitObjectivePlugin
from grid_universe.plugins.objective_push.plugin import PushObjectivePlugin
from grid_universe.plugins.objective_unlock.plugin import UnlockObjectivePlugin
from grid_universe.plugins.overlap.plugin import OverlapPlugin
from grid_universe.plugins.pickup.plugin import PickupPlugin
from grid_universe.plugins.portal.plugin import PortalPlugin
from grid_universe.plugins.position.plugin import PositionPlugin
from grid_universe.plugins.push.plugin import PushPlugin
from grid_universe.plugins.score.plugin import ScorePlugin
from grid_universe.plugins.status.plugin import StatusPlugin
from grid_universe.plugins.terminal.plugin import TerminalPlugin


def add_default_plugins(app: App) -> None:
    app.add_plugin(AgentPlugin())
    app.add_plugin(PositionPlugin())
    app.add_plugin(MovementPlugin())
    app.add_plugin(OverlapPlugin())
    app.add_plugin(BlockingPlugin())
    app.add_plugin(PatrolAIPlugin())
    app.add_plugin(GreedyChaseAIPlugin())
    app.add_plugin(PathChaseAIPlugin())
    app.add_plugin(CardinalMovementPlugin())
    app.add_plugin(WraparoundMovementPlugin())
    app.add_plugin(MirrorMovementPlugin())
    app.add_plugin(SlipperyMovementPlugin())
    app.add_plugin(WindyMovementPlugin())
    app.add_plugin(GravityMovementPlugin())
    app.add_plugin(PushPlugin())
    app.add_plugin(PortalPlugin())
    app.add_plugin(PickupPlugin())
    app.add_plugin(InventoryPlugin())
    app.add_plugin(DoorKeyPlugin())
    app.add_plugin(DamagePlugin())
    app.add_plugin(ScorePlugin())
    app.add_plugin(StatusPlugin())
    app.add_plugin(SpeedBoostPlugin())
    app.add_plugin(PhasingPlugin())
    app.add_plugin(ImmunityPlugin())
    app.add_plugin(ExitObjectivePlugin())
    app.add_plugin(CollectObjectivePlugin())
    app.add_plugin(CollectExitObjectivePlugin())
    app.add_plugin(UnlockObjectivePlugin())
    app.add_plugin(PushObjectivePlugin())
    app.add_plugin(TerminalPlugin())
    app.add_plugin(ClockPlugin())
    app.add_plugin(LifecyclePlugin())


def add_environment_plugins(app: App) -> None:
    add_default_plugins(app)
    app.add_plugin(ObservationInfoPlugin())
    app.add_plugin(ObservationGridPlugin())
    app.add_plugin(ObservationImagePlugin())


@lru_cache(maxsize=1)
def default_app() -> App:
    app = App()
    add_default_plugins(app)
    app.finalize()
    return app

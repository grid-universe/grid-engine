from functools import lru_cache
from typing import Literal, cast

from grid_universe.core.app import App
from grid_universe.core.world import World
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
from grid_universe.plugins.movement.resources import ActiveMovementRule

MovementName = Literal[
    "cardinal",
    "wraparound",
    "mirror",
    "slippery",
    "windy",
    "gravity",
]
ObjectiveName = Literal["exit", "collect", "collect_exit", "unlock", "push"]
ObservationName = Literal["none", "grid", "image"]

MOVEMENT_PLUGINS = {
    "cardinal": CardinalMovementPlugin,
    "wraparound": WraparoundMovementPlugin,
    "mirror": MirrorMovementPlugin,
    "slippery": SlipperyMovementPlugin,
    "windy": WindyMovementPlugin,
    "gravity": GravityMovementPlugin,
}

OBJECTIVE_PLUGINS = {
    "exit": ExitObjectivePlugin,
    "collect": CollectObjectivePlugin,
    "collect_exit": CollectExitObjectivePlugin,
    "unlock": UnlockObjectivePlugin,
    "push": PushObjectivePlugin,
}


def add_default_plugins(
    app: App,
    *,
    movement: MovementName = "cardinal",
    objective: ObjectiveName = "exit",
    observation: ObservationName = "none",
) -> None:
    movement_plugin = MOVEMENT_PLUGINS[movement]
    objective_plugin = OBJECTIVE_PLUGINS[objective]

    app.add_plugin(AgentPlugin())
    app.add_plugin(PositionPlugin())
    app.add_plugin(MovementPlugin())
    app.add_plugin(OverlapPlugin())
    app.add_plugin(BlockingPlugin())
    app.add_plugin(PatrolAIPlugin())
    app.add_plugin(GreedyChaseAIPlugin())
    app.add_plugin(PathChaseAIPlugin())
    app.add_plugin(movement_plugin())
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
    app.add_plugin(objective_plugin())
    app.add_plugin(TerminalPlugin())
    app.add_plugin(ClockPlugin())
    app.add_plugin(LifecyclePlugin())
    add_observation_plugins(app, observation=observation)


def add_observation_plugins(
    app: App,
    *,
    observation: ObservationName,
) -> None:
    if observation == "none":
        return
    if observation == "grid":
        app.add_plugin(ObservationGridPlugin())
        return
    if observation == "image":
        app.add_plugin(ObservationInfoPlugin())
        app.add_plugin(ObservationImagePlugin())
        return
    raise ValueError(f"Unsupported observation: {observation}")


@lru_cache(maxsize=None)
def default_app(
    movement: MovementName = "cardinal",
    objective: ObjectiveName = "exit",
    observation: ObservationName = "none",
) -> App:
    app = App()
    add_default_plugins(
        app, movement=movement, objective=objective, observation=observation
    )
    app.finalize()
    return app


def default_app_for_world(
    world: World,
    *,
    observation: ObservationName = "none",
) -> App:
    from grid_universe.gridstate.convert import objective_name

    movement = world.resources.get(ActiveMovementRule).name
    if movement not in MOVEMENT_PLUGINS:
        raise ValueError(f"Unsupported movement rule: {movement}")
    return default_app(cast(MovementName, movement), objective_name(world), observation)

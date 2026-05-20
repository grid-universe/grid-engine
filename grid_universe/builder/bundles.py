from __future__ import annotations

from typing import Literal, TypeVar

from grid_universe.core.plugin import PluginType
from grid_universe.plugins.ai_greedy_chase.plugin import GreedyChaseAIPlugin
from grid_universe.plugins.ai_path_chase.plugin import PathChaseAIPlugin
from grid_universe.plugins.ai_patrol.plugin import PatrolAIPlugin
from grid_universe.plugins.appearance.plugin import AppearancePlugin
from grid_universe.plugins.clock.plugin import ClockPlugin
from grid_universe.plugins.damage.plugin import DamagePlugin
from grid_universe.plugins.doorkey.plugin import DoorKeyPlugin
from grid_universe.plugins.effect_immunity.plugin import ImmunityPlugin
from grid_universe.plugins.effect_phasing.plugin import PhasingPlugin
from grid_universe.plugins.effect_speed_boost.plugin import SpeedBoostPlugin
from grid_universe.plugins.inventory.plugin import InventoryPlugin
from grid_universe.plugins.loss_agent_death.plugin import AgentDeathLossPlugin
from grid_universe.plugins.loss_turn_limit.plugin import TurnLimitLossPlugin
from grid_universe.plugins.movement_cardinal.plugin import CardinalMovementPlugin
from grid_universe.plugins.movement_gravity.plugin import GravityMovementPlugin
from grid_universe.plugins.movement_mirror.plugin import MirrorMovementPlugin
from grid_universe.plugins.movement_slippery.plugin import SlipperyMovementPlugin
from grid_universe.plugins.movement_windy.plugin import WindyMovementPlugin
from grid_universe.plugins.movement_wraparound.plugin import WraparoundMovementPlugin
from grid_universe.plugins.objective_collect.plugin import CollectObjectivePlugin
from grid_universe.plugins.objective_exit.plugin import ExitObjectivePlugin
from grid_universe.plugins.objective_push.plugin import PushObjectivePlugin
from grid_universe.plugins.objective_unlock.plugin import UnlockObjectivePlugin
from grid_universe.plugins.observation_grid.plugin import ObservationGridPlugin
from grid_universe.plugins.observation_image.plugin import ObservationImagePlugin
from grid_universe.plugins.observation_info.plugin import ObservationInfoPlugin
from grid_universe.plugins.pickup.plugin import PickupPlugin
from grid_universe.plugins.portal.plugin import PortalPlugin
from grid_universe.plugins.push.plugin import PushPlugin
from grid_universe.plugins.score.plugin import PickupRewardPlugin, ScorePlugin

MovementName = Literal[
    "cardinal",
    "wraparound",
    "mirror",
    "slippery",
    "windy",
    "gravity",
]
ObjectiveName = Literal["exit", "collect", "unlock", "push"]
ObjectiveNames = tuple[ObjectiveName, ...]
ObservationName = Literal["none", "grid", "image"]

PowerupName = Literal["speed_boost", "phasing", "immunity"]
AIName = Literal["patrol", "greedy_chase", "path_chase"]
SelectionName = TypeVar("SelectionName", bound=str)


MOVEMENT_PLUGINS: dict[MovementName, PluginType] = {
    "cardinal": CardinalMovementPlugin,
    "wraparound": WraparoundMovementPlugin,
    "mirror": MirrorMovementPlugin,
    "slippery": SlipperyMovementPlugin,
    "windy": WindyMovementPlugin,
    "gravity": GravityMovementPlugin,
}

OBJECTIVE_PLUGINS: dict[ObjectiveName, PluginType] = {
    "exit": ExitObjectivePlugin,
    "collect": CollectObjectivePlugin,
    "unlock": UnlockObjectivePlugin,
    "push": PushObjectivePlugin,
}

_POWERUP_PLUGINS: dict[PowerupName, PluginType] = {
    "speed_boost": SpeedBoostPlugin,
    "phasing": PhasingPlugin,
    "immunity": ImmunityPlugin,
}

_AI_PLUGINS: dict[AIName, PluginType] = {
    "patrol": PatrolAIPlugin,
    "greedy_chase": GreedyChaseAIPlugin,
    "path_chase": PathChaseAIPlugin,
}


def clock() -> tuple[PluginType, ...]:
    return (ClockPlugin,)


def movement(name: MovementName) -> tuple[PluginType, ...]:
    return (MOVEMENT_PLUGINS[name],)


def objectives(*names: ObjectiveName) -> tuple[PluginType, ...]:
    _require_non_empty(names, "objectives")
    _require_unique(names, "objective")
    return tuple(OBJECTIVE_PLUGINS[name] for name in names)


def pickup() -> tuple[PluginType, ...]:
    return (PickupPlugin,)


def inventory() -> tuple[PluginType, ...]:
    return (InventoryPlugin,)


def doors() -> tuple[PluginType, ...]:
    return (DoorKeyPlugin,)


def portals() -> tuple[PluginType, ...]:
    return (PortalPlugin,)


def pushing() -> tuple[PluginType, ...]:
    return (PushPlugin,)


def damage() -> tuple[PluginType, ...]:
    return (DamagePlugin,)


def loss_agent_death() -> tuple[PluginType, ...]:
    return (AgentDeathLossPlugin,)


def loss_turn_limit() -> tuple[PluginType, ...]:
    return (TurnLimitLossPlugin,)


def score() -> tuple[PluginType, ...]:
    return (ScorePlugin, PickupRewardPlugin)


def powerups(*names: PowerupName) -> tuple[PluginType, ...]:
    _require_non_empty(names, "powerups")
    _require_unique(names, "powerup")
    return tuple(_POWERUP_PLUGINS[name] for name in names)


def ai(*names: AIName) -> tuple[PluginType, ...]:
    _require_non_empty(names, "ai")
    _require_unique(names, "ai")
    return tuple(_AI_PLUGINS[name] for name in names)


def observation(name: ObservationName) -> tuple[PluginType, ...]:
    if name == "none":
        return ()
    if name == "grid":
        return (AppearancePlugin, ObservationGridPlugin)
    if name == "image":
        return (AppearancePlugin, ObservationInfoPlugin, ObservationImagePlugin)
    raise ValueError(f"Unsupported observation: {name}")


def default_bundles(
    *,
    movement_name: MovementName = "cardinal",
    objective_names: ObjectiveNames = ("exit",),
    observation_name: ObservationName = "none",
) -> tuple[PluginType, ...]:
    return (
        *movement(movement_name),
        *objectives(*objective_names),
        *score(),
        *pickup(),
        *inventory(),
        *doors(),
        *portals(),
        *pushing(),
        *damage(),
        *loss_agent_death(),
        *loss_turn_limit(),
        *powerups("speed_boost", "phasing", "immunity"),
        *ai("patrol", "greedy_chase", "path_chase"),
        *observation(observation_name),
    )


def _require_non_empty(values: tuple[object, ...], label: str) -> None:
    if not values:
        raise ValueError(f"{label} requires at least one selection")


def _require_unique(values: tuple[str, ...], label: str) -> None:
    if len(values) != len(set(values)):
        duplicates = ", ".join(v for v in values if values.count(v) > 1)
        raise ValueError(f"Duplicate {label}: {duplicates}")


__all__ = [
    "AIName",
    "MovementName",
    "ObjectiveName",
    "ObjectiveNames",
    "ObservationName",
    "PowerupName",
    "ai",
    "clock",
    "damage",
    "default_bundles",
    "doors",
    "inventory",
    "loss_agent_death",
    "loss_turn_limit",
    "movement",
    "objectives",
    "observation",
    "pickup",
    "portals",
    "powerups",
    "pushing",
    "score",
]

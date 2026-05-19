from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.plugins.agent.resources import AgentAction
from grid_universe.plugins.effect.components import Status
from grid_universe.plugins.effect.ops import (
    collect_effect_powerups,
    publish_effect_metadata,
)
from grid_universe.plugins.effect.ops import use_effect
from grid_universe.plugins.effect_speed_boost.components import (
    GrantsSpeedBoost,
    SpeedBoost,
)
from grid_universe.plugins.metadata.ops import publish_entity_state
from grid_universe.plugins.movement.actions import MoveAction
from grid_universe.plugins.movement.intents import OverrideMoveBudgetIntent

COLLECT_SPEED_BOOST_POWERUPS_READER = "grid.effect.speed_boost.collect"


def collect_speed_boost_powerups_system(world: World) -> None:
    collect_effect_powerups(
        world,
        reader_id=COLLECT_SPEED_BOOST_POWERUPS_READER,
        grant_type=GrantsSpeedBoost,
        make_effect=lambda grant: SpeedBoost(move_budget=grant.move_budget),
    )


def speed_boost_budget_system(world: World) -> None:
    context = world.resources.get(AgentAction)
    if not isinstance(context.action, MoveAction):
        return
    status = world.get(context.agent_id, Status)
    if status is None:
        return
    effect_id = use_effect(world, status, SpeedBoost)
    if effect_id is None:
        return
    move_budget = world.components(SpeedBoost)[effect_id].move_budget
    world.intents.emit(OverrideMoveBudgetIntent(value=move_budget))


def publish_metadata_system(world: World) -> None:
    publish_effect_metadata(
        world,
        grant_type=GrantsSpeedBoost,
        effect_type=SpeedBoost,
        tag="speed",
        effect_name="SPEEDBOOST",
        publish_effect=_publish_speed_boost_metadata,
    )


def _publish_speed_boost_metadata(
    world: World, entity_id: EntityID, speed_boost: SpeedBoost
) -> None:
    publish_entity_state(world, entity_id, "move_budget", speed_boost.move_budget)

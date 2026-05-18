from grid_universe.core.world import World
from grid_universe.plugins.agent.resources import AgentAction
from grid_universe.plugins.effect_speed_boost.components import (
    GrantsSpeedBoost,
    SpeedBoost,
)
from grid_universe.plugins.lifecycle.intents import RemoveEntityIntent
from grid_universe.plugins.metadata.commands import (
    add_tag,
    publish_entity_state,
)
from grid_universe.plugins.movement.actions import MoveAction
from grid_universe.plugins.movement.intents import OverrideMoveBudgetIntent
from grid_universe.plugins.pickup.events import ItemCollected
from grid_universe.plugins.status.components import Status
from grid_universe.plugins.status.effects import valid_effect
from grid_universe.plugins.status.instances import spawn_status_effect
from grid_universe.plugins.status.intents import GrantStatusEffectIntent
from grid_universe.plugins.status.usage import use_status_effect


def collect_speed_boost_powerups_system(world: World) -> None:
    for event in world.events.read(ItemCollected, "grid.effect.speed_boost.collect"):
        grant = world.get(event.item_id, GrantsSpeedBoost)
        if grant is None:
            continue
        if world.get(event.collector_id, Status) is not None and valid_effect(
            world, event.item_id
        ):
            effect_id = spawn_status_effect(
                world,
                event.item_id,
                SpeedBoost(move_budget=grant.move_budget),
            )
            world.intents.emit(GrantStatusEffectIntent(event.collector_id, effect_id))
        world.intents.emit(RemoveEntityIntent(event.item_id))


def speed_boost_budget_system(world: World) -> None:
    context = world.resources.get(AgentAction)
    if not isinstance(context.action, MoveAction):
        return
    status = world.get(context.agent_id, Status)
    if status is None:
        return
    effect_id = use_status_effect(world, status, SpeedBoost)
    if effect_id is None:
        return
    move_budget = world.components(SpeedBoost)[effect_id].move_budget
    world.intents.emit(OverrideMoveBudgetIntent(value=move_budget))


def publish_metadata_system(world: World) -> None:
    for entity_id in world.components(GrantsSpeedBoost):
        add_tag(world, entity_id, "speed")
    for entity_id, speed_boost in world.components(SpeedBoost).items():
        add_tag(world, entity_id, "speed")
        publish_entity_state(world, entity_id, "effect_type", "SPEEDBOOST")
        publish_entity_state(world, entity_id, "move_budget", speed_boost.move_budget)

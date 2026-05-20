from grid_universe.core.world import World
from grid_universe.plugins.lifecycle.intents import RemoveEntityIntent
from grid_universe.plugins.metadata.components import EntityRefs
from grid_universe.plugins.metadata.ops import (
    publish_entity_state,
)
from grid_universe.plugins.effect.components import Status, TimeLimit, UsageLimit
from grid_universe.plugins.effect.ops import spawn_effect
from grid_universe.plugins.effect.queries import valid_effect
from grid_universe.plugins.effect.intents import (
    GrantEffectIntent,
    UseEffectIntent,
)
from grid_universe.plugins.effect.resources import (
    PreviousStatuses,
    EffectUses,
)


def prepare_effect_uses_system(world: World) -> None:
    world.resources.get(EffectUses).effect_ids.clear()


def snapshot_status_system(world: World) -> None:
    world.resources.get(PreviousStatuses).values = dict(world.components(Status))


def effect_tick_system(world: World) -> None:
    time_limits = world.components(TimeLimit)
    for status in world.resources.get(PreviousStatuses).values.values():
        for effect_id in status.effect_ids:
            if effect_id in time_limits:
                time_limits[effect_id] = TimeLimit(time_limits[effect_id].amount - 1)


def apply_effect_uses_system(world: World) -> None:
    uses = world.resources.get(EffectUses).effect_ids
    for intent in world.intents.drain(UseEffectIntent):
        uses.append(intent.effect_id)

    usage_limits = world.components(UsageLimit)
    for effect_id in set(uses):
        usage_limit = usage_limits.get(effect_id)
        if usage_limit is not None:
            usage_limits[effect_id] = UsageLimit(
                usage_limit.amount - uses.count(effect_id)
            )
    uses.clear()


def grant_effects_system(world: World) -> None:
    for intent in world.intents.drain(GrantEffectIntent):
        status = world.get(intent.entity_id, Status)
        if status is None:
            continue
        if not valid_effect(world, intent.source_id):
            continue
        effect_id = spawn_effect(world, intent.source_id, *intent.components)
        world.set_component(
            intent.entity_id,
            Status,
            Status(status.effect_ids | {effect_id}),
        )


def effect_cleanup_system(world: World) -> None:
    time_limits = world.components(TimeLimit)
    usage_limits = world.components(UsageLimit)
    statuses = world.components(Status)
    for entity_id, status in list(statuses.items()):
        effect_ids = set(status.effect_ids)
        removed: set[int] = set()
        for effect_id in list(effect_ids):
            orphaned = effect_id not in world.entities
            expired = (
                effect_id in time_limits
                and time_limits[effect_id].amount <= 0
                or effect_id in usage_limits
                and usage_limits[effect_id].amount <= 0
            )
            if orphaned or expired:
                effect_ids.remove(effect_id)
                removed.add(effect_id)
        if not removed:
            continue
        statuses[entity_id] = Status(effect_ids)
        for effect_id in removed:
            world.intents.emit(RemoveEntityIntent(effect_id))


def publish_state_system(world: World) -> None:
    for entity_id, status in world.components(Status).items():
        publish_entity_state(
            world, entity_id, "effects", EntityRefs(tuple(sorted(status.effect_ids)))
        )
    for entity_id, time_limit in world.components(TimeLimit).items():
        publish_entity_state(world, entity_id, "limit_type", "TIME")
        publish_entity_state(world, entity_id, "limit_amount", time_limit.amount)
    for entity_id, usage_limit in world.components(UsageLimit).items():
        publish_entity_state(world, entity_id, "limit_type", "USAGE")
        publish_entity_state(world, entity_id, "limit_amount", usage_limit.amount)

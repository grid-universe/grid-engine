from collections.abc import Iterable

from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.plugins.status.components import TimeLimit, UsageLimit
from grid_universe.plugins.status.intents import UseStatusEffectIntent
from grid_universe.plugins.status.resources import StatusEffectUses


def valid_effect(world: World, entity_id: EntityID) -> bool:
    time_limit = world.get(entity_id, TimeLimit)
    if time_limit is not None and time_limit.amount <= 0:
        return False
    remaining_uses = _remaining_uses(world, entity_id)
    return remaining_uses is None or remaining_uses > 0


def first_effect(
    world: World,
    effect_ids: Iterable[EntityID],
    effect_types: type[object] | tuple[type[object], ...],
) -> EntityID | None:
    if isinstance(effect_types, type):
        effect_types = (effect_types,)
    stores = [world.components(effect_type) for effect_type in effect_types]
    for effect_id in effect_ids:
        if any(effect_id in store for store in stores) and valid_effect(
            world, effect_id
        ):
            return effect_id
    return None


def _pending_uses(world: World, entity_id: EntityID) -> int:
    return sum(
        1
        for intent in world.intents.get(UseStatusEffectIntent)
        if intent.effect_id == entity_id
    )


def _remaining_uses(world: World, entity_id: EntityID) -> int | None:
    usage_limit = world.get(entity_id, UsageLimit)
    if usage_limit is None:
        return None
    used = world.resources.get(StatusEffectUses).effect_ids.count(entity_id)
    return usage_limit.amount - used - _pending_uses(world, entity_id)

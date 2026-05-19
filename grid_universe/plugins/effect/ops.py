from collections.abc import Callable
from typing import TypeVar

from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.plugins.effect.components import Status, TimeLimit, UsageLimit
from grid_universe.plugins.effect.intents import GrantEffectIntent, UseEffectIntent
from grid_universe.plugins.effect.queries import first_effect, valid_effect
from grid_universe.plugins.lifecycle.intents import RemoveEntityIntent
from grid_universe.plugins.metadata.ops import add_tag, publish_entity_state
from grid_universe.plugins.pickup.messages import ItemCollected

GrantT = TypeVar("GrantT")
EffectT = TypeVar("EffectT")
EffectFactory = Callable[[GrantT], object]
EffectPublisher = Callable[[World, EntityID, EffectT], None]


def spawn_effect(
    world: World,
    source_id: EntityID,
    *components: object,
) -> EntityID:
    effect_components = list(components)
    for component_type in (TimeLimit, UsageLimit):
        limit = world.get(source_id, component_type)
        if limit is not None:
            effect_components.append(limit)
    return world.commands.spawn(*effect_components)


def use_effect(
    world: World,
    status: Status,
    effect_types: type[object] | tuple[type[object], ...],
) -> EntityID | None:
    effect_id = first_effect(world, status.effect_ids, effect_types)
    if effect_id is None:
        return None
    world.intents.emit(UseEffectIntent(effect_id))
    return effect_id


def collect_effect_powerups(
    world: World,
    *,
    reader_id: str,
    grant_type: type[GrantT],
    make_effect: EffectFactory[GrantT],
) -> None:
    for message in world.messages.read(ItemCollected, reader_id):
        grant = world.get(message.item_id, grant_type)
        if grant is None:
            continue
        if world.get(message.collector_id, Status) is not None and valid_effect(
            world, message.item_id
        ):
            world.intents.emit(
                GrantEffectIntent(
                    message.collector_id, message.item_id, (make_effect(grant),)
                )
            )
        world.intents.emit(RemoveEntityIntent(message.item_id))


def publish_effect_metadata(
    world: World,
    *,
    grant_type: type[object],
    effect_type: type[EffectT],
    tag: str,
    effect_name: str,
    publish_effect: EffectPublisher[EffectT] | None = None,
) -> None:
    for entity_id in world.components(grant_type):
        add_tag(world, entity_id, tag)
    for entity_id, effect in world.components(effect_type).items():
        add_tag(world, entity_id, tag)
        publish_entity_state(world, entity_id, "effect_type", effect_name)
        if publish_effect is not None:
            publish_effect(world, entity_id, effect)

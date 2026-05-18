from grid_universe.core.world import World
from grid_universe.plugins.damage.intents import DamageIntent, MitigateDamageIntent
from grid_universe.plugins.effect_immunity.components import GrantsImmunity, Immunity
from grid_universe.plugins.lifecycle.intents import RemoveEntityIntent
from grid_universe.plugins.metadata.commands import (
    add_tag,
    publish_entity_state,
)
from grid_universe.plugins.pickup.events import ItemCollected
from grid_universe.plugins.status.components import Status
from grid_universe.plugins.status.effects import valid_effect
from grid_universe.plugins.status.instances import spawn_status_effect
from grid_universe.plugins.status.intents import GrantStatusEffectIntent
from grid_universe.plugins.status.usage import use_status_effect


def collect_immunity_powerups_system(world: World) -> None:
    for event in world.events.read(ItemCollected, "grid.effect.immunity.collect"):
        if not world.has(event.item_id, GrantsImmunity):
            continue
        if world.get(event.collector_id, Status) is not None and valid_effect(
            world, event.item_id
        ):
            effect_id = spawn_status_effect(
                world,
                event.item_id,
                Immunity(),
            )
            world.intents.emit(GrantStatusEffectIntent(event.collector_id, effect_id))
        world.intents.emit(RemoveEntityIntent(event.item_id))


def mitigate_immune_damage_system(world: World) -> None:
    for intent in world.intents.get(DamageIntent):
        status = world.get(intent.target_id, Status)
        if status is not None and use_status_effect(world, status, Immunity):
            world.intents.emit(
                MitigateDamageIntent(intent.target_id, intent.damager_id)
            )


def publish_metadata_system(world: World) -> None:
    for entity_id in world.components(GrantsImmunity):
        add_tag(world, entity_id, "immunity")
    for entity_id in world.components(Immunity):
        add_tag(world, entity_id, "immunity")
        publish_entity_state(world, entity_id, "effect_type", "IMMUNITY")

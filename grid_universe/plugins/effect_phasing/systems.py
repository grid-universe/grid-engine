from grid_universe.core.world import World
from grid_universe.plugins.damage.intents import DamageIntent, MitigateDamageIntent
from grid_universe.plugins.effect_phasing.components import GrantsPhasing, Phasing
from grid_universe.plugins.lifecycle.intents import RemoveEntityIntent
from grid_universe.plugins.metadata.commands import (
    add_tag,
    publish_entity_state,
)
from grid_universe.plugins.movement.intents import BypassMoveIntent, MoveIntent
from grid_universe.plugins.pickup.events import ItemCollected
from grid_universe.plugins.status.components import Status
from grid_universe.plugins.status.effects import valid_effect
from grid_universe.plugins.status.instances import spawn_status_effect
from grid_universe.plugins.status.intents import GrantStatusEffectIntent
from grid_universe.plugins.status.usage import use_status_effect


def collect_phasing_powerups_system(world: World) -> None:
    for event in world.events.read(ItemCollected, "grid.effect.phasing.collect"):
        if not world.has(event.item_id, GrantsPhasing):
            continue
        if world.get(event.collector_id, Status) is not None and valid_effect(
            world, event.item_id
        ):
            effect_id = spawn_status_effect(
                world,
                event.item_id,
                Phasing(),
            )
            world.intents.emit(GrantStatusEffectIntent(event.collector_id, effect_id))
        world.intents.emit(RemoveEntityIntent(event.item_id))


def phase_move_intents_system(world: World) -> None:
    for intent in world.intents.get(MoveIntent):
        status = world.get(intent.entity_id, Status)
        if status is not None and use_status_effect(world, status, Phasing):
            world.intents.emit(BypassMoveIntent(intent.entity_id))


def phase_damage_intents_system(world: World) -> None:
    for intent in world.intents.get(DamageIntent):
        status = world.get(intent.target_id, Status)
        if status is not None and use_status_effect(world, status, Phasing):
            world.intents.emit(
                MitigateDamageIntent(intent.target_id, intent.damager_id)
            )


def publish_metadata_system(world: World) -> None:
    for entity_id in world.components(GrantsPhasing):
        add_tag(world, entity_id, "phasing")
    for entity_id in world.components(Phasing):
        add_tag(world, entity_id, "phasing")
        publish_entity_state(world, entity_id, "effect_type", "PHASING")

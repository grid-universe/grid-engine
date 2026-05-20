from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.plugins.damage.components import Damage, Dead, Health, LethalDamage
from grid_universe.plugins.damage.messages import EntityDied
from grid_universe.plugins.damage.intents import DamageIntent, MitigateDamageIntent
from grid_universe.plugins.damage.resources import DamageHitPairs, DamageMitigationPairs
from grid_universe.plugins.metadata.ops import (
    add_tag,
    publish_entity_state,
)
from grid_universe.plugins.overlap.messages import EntityContacted

COLLECT_DAMAGE_INTENTS_READER = "grid.damage.collect_intents"


def prepare_damage_system(world: World) -> None:
    world.resources.get(DamageHitPairs).hit_pairs.clear()
    world.resources.get(DamageMitigationPairs).mitigated_pairs.clear()


def collect_damage_intents_system(world: World) -> None:
    damager_ids = set(world.components(Damage)) | set(world.components(LethalDamage))
    for message in world.messages.read(EntityContacted, COLLECT_DAMAGE_INTENTS_READER):
        _collect_damage_intent(world, message.first_id, message.second_id, damager_ids)
        _collect_damage_intent(world, message.second_id, message.first_id, damager_ids)


def collect_damage_mitigation_intents_system(world: World) -> None:
    mitigations = world.resources.get(DamageMitigationPairs).mitigated_pairs
    for intent in world.intents.drain(MitigateDamageIntent):
        mitigations.add((intent.target_id, intent.damager_id))


def apply_damage_intents_system(world: World) -> None:
    for intent in world.intents.drain(DamageIntent):
        _apply_single_damage(world, intent)


def _collect_damage_intent(
    world: World,
    target_id: EntityID,
    damager_id: EntityID,
    damager_ids: set[EntityID],
) -> None:
    if damager_id not in damager_ids or world.has(target_id, Dead):
        return
    health = world.get(target_id, Health)
    if health is None:
        return
    amount = world.components(Damage).get(damager_id, Damage(0)).amount
    if amount < 0:
        raise ValueError(f"Damager {damager_id} has negative damage: {amount}")
    world.intents.emit(
        DamageIntent(
            target_id=target_id,
            damager_id=damager_id,
            amount=amount,
            lethal=world.has(damager_id, LethalDamage),
        )
    )


def _apply_single_damage(world: World, intent: DamageIntent) -> None:
    hit_key = (intent.target_id, intent.damager_id)
    hits = world.resources.get(DamageHitPairs).hit_pairs
    mitigations = world.resources.get(DamageMitigationPairs).mitigated_pairs
    if hit_key in hits or hit_key in mitigations:
        return
    health = world.get(intent.target_id, Health)
    if health is None:
        return
    if intent.lethal:
        next_health = Health(0, health.max)
    else:
        next_health = Health(max(0, health.current - intent.amount), health.max)
    world.components(Health)[intent.target_id] = next_health
    hits.add(hit_key)
    if next_health.current <= 0:
        world.commands.add_component(intent.target_id, Dead())
        world.messages.emit(EntityDied(intent.target_id))


def publish_metadata_system(world: World) -> None:
    for entity_id, health in world.components(Health).items():
        publish_entity_state(world, entity_id, "health_current", health.current)
        publish_entity_state(world, entity_id, "health_max", health.max)
    for entity_id in world.components(Dead):
        add_tag(world, entity_id, "dead")

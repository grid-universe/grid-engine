from grid_universe.plugins.damage.intents import DamageIntent, MitigateDamageIntent
from grid_universe.plugins.effect_immunity.components import GrantsImmunity, Immunity
from grid_universe.plugins.effect_immunity.systems import (
    collect_immunity_powerups_system,
    mitigate_immune_damage_system,
)
from grid_universe.plugins.lifecycle.intents import RemoveEntityIntent
from grid_universe.plugins.pickup.events import ItemCollected
from grid_universe.plugins.status.components import Status, TimeLimit
from grid_universe.plugins.status.intents import GrantStatusEffectIntent
from tests.plugins.helpers import add_entity, make_world


def test_collect_immunity_powerups_system_spawns_active_effect() -> None:
    world = make_world()
    collector_id = add_entity(world, None, Status(set()))
    item_id = add_entity(world, None, GrantsImmunity(), TimeLimit(2))
    world.events.emit(ItemCollected(collector_id, item_id))

    collect_immunity_powerups_system(world)

    grant_intents = world.intents.get(GrantStatusEffectIntent)
    assert len(grant_intents) == 1
    effect_id = grant_intents[0].effect_id
    assert grant_intents == [GrantStatusEffectIntent(collector_id, effect_id)]
    assert world.get(effect_id, Immunity) == Immunity()
    assert world.get(effect_id, TimeLimit) == TimeLimit(2)
    assert world.intents.get(RemoveEntityIntent) == [RemoveEntityIntent(item_id)]


def test_mitigate_immune_damage_system_emits_damage_mitigation_intent() -> None:
    world = make_world()
    effect_id = add_entity(world, None, Immunity())
    target_id = add_entity(world, None, Status({effect_id}))
    world.intents.emit(DamageIntent(target_id, damager_id=3, amount=1))

    mitigate_immune_damage_system(world)

    assert world.intents.get(MitigateDamageIntent) == [
        MitigateDamageIntent(target_id, damager_id=3)
    ]

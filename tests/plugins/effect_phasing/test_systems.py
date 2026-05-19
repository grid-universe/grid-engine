from grid_universe.plugins.damage.intents import DamageIntent, MitigateDamageIntent
from grid_universe.plugins.blocking.components import Blocking
from grid_universe.plugins.blocking.systems import block_move_intents_system
from grid_universe.plugins.effect_phasing.components import GrantsPhasing, Phasing
from grid_universe.plugins.effect_phasing.systems import (
    collect_phasing_powerups_system,
    phase_damage_intents_system,
    phase_move_intents_system,
)
from grid_universe.plugins.lifecycle.intents import RemoveEntityIntent
from grid_universe.plugins.movement.events import MoveSucceeded
from grid_universe.plugins.movement.intents import BypassMoveIntent, MoveIntent
from grid_universe.plugins.movement.systems import (
    apply_move_block_intents_system,
    apply_move_bypass_intents_system,
    resolve_move_intents_system,
)
from grid_universe.plugins.pickup.events import ItemCollected
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.systems import apply_position_resolve_intents_system
from grid_universe.plugins.effect.components import Status, UsageLimit
from grid_universe.plugins.effect.intents import GrantEffectIntent
from tests.plugins.helpers import add_entity, make_world


def test_collect_phasing_powerups_system_spawns_active_effect() -> None:
    world = make_world()
    collector_id = add_entity(world, None, Status(set()))
    item_id = add_entity(world, None, GrantsPhasing(), UsageLimit(2))
    world.events.emit(ItemCollected(collector_id, item_id))

    collect_phasing_powerups_system(world)

    grant_intents = world.intents.get(GrantEffectIntent)
    assert len(grant_intents) == 1
    effect_id = grant_intents[0].effect_id
    assert grant_intents == [GrantEffectIntent(collector_id, effect_id)]
    assert world.get(effect_id, Phasing) == Phasing()
    assert world.get(effect_id, UsageLimit) == UsageLimit(2)
    assert world.intents.get(RemoveEntityIntent) == [RemoveEntityIntent(item_id)]


def test_phase_move_intents_system_emits_movement_bypass_intent() -> None:
    world = make_world()
    effect_id = add_entity(world, None, Phasing())
    entity_id = add_entity(world, Position(0, 0), Status({effect_id}))
    world.intents.emit(MoveIntent(entity_id, Position(1, 0)))

    phase_move_intents_system(world)

    assert world.intents.get(BypassMoveIntent) == [BypassMoveIntent(entity_id)]


def test_phasing_bypass_allows_movement_through_blocking() -> None:
    world = make_world()
    entity_id = add_entity(world, Position(0, 0))
    effect_id = add_entity(world, None, Phasing())
    world.add_component(entity_id, Status({effect_id}))
    add_entity(world, Position(1, 0), Blocking())
    world.intents.emit(MoveIntent(entity_id, Position(1, 0)))

    phase_move_intents_system(world)
    apply_move_bypass_intents_system(world)
    block_move_intents_system(world)
    apply_move_block_intents_system(world)
    resolve_move_intents_system(world)
    apply_position_resolve_intents_system(world)

    assert world.get(entity_id, Position) == Position(1, 0)
    assert world.events.get(MoveSucceeded) == [
        MoveSucceeded(entity_id, Position(0, 0), Position(1, 0))
    ]


def test_phase_damage_intents_system_emits_damage_mitigation_intent() -> None:
    world = make_world()
    effect_id = add_entity(world, None, Phasing())
    target_id = add_entity(world, None, Status({effect_id}))
    world.intents.emit(DamageIntent(target_id, damager_id=3, amount=1))

    phase_damage_intents_system(world)

    assert world.intents.get(MitigateDamageIntent) == [
        MitigateDamageIntent(target_id, damager_id=3)
    ]

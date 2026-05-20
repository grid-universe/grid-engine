import pytest

from grid_universe.core.world import World
from grid_universe.plugins.damage.components import Damage, Dead, Health, LethalDamage
from grid_universe.plugins.damage.messages import EntityDied
from grid_universe.plugins.damage.intents import DamageIntent
from grid_universe.plugins.damage.resources import DamageHitPairs
from grid_universe.plugins.damage.systems import (
    collect_damage_mitigation_intents_system,
    collect_damage_intents_system,
    apply_damage_intents_system,
    prepare_damage_system,
)
from grid_universe.plugins.effect_immunity.components import Immunity
from grid_universe.plugins.effect_immunity.systems import mitigate_immune_damage_system
from grid_universe.plugins.overlap.systems import detect_overlap_system
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.effect.components import Status
from tests.plugins.helpers import add_entity, make_world, record_position_delta


def _prepare(world: World) -> None:
    prepare_damage_system(world)


def _resolve_damage(world: World, *, mitigate: bool = False) -> None:
    detect_overlap_system(world)
    collect_damage_intents_system(world)
    if mitigate:
        mitigate_immune_damage_system(world)
    collect_damage_mitigation_intents_system(world)
    apply_damage_intents_system(world)
    world.commands.apply()


def test_prepare_damage_system_creates_and_clears_hit_cache() -> None:
    world = make_world()
    world.resources.add(DamageHitPairs({(1, 2)}))

    prepare_damage_system(world)

    assert world.resources.get(DamageHitPairs).hit_pairs == set()


def test_apply_damage_intents_system_applies_damage_for_overlapping_entities() -> None:
    world = make_world()
    target_id = add_entity(world, Position(0, 0), Health(10, 10))
    add_entity(world, Position(0, 0), Damage(4))
    _prepare(world)

    _resolve_damage(world)

    assert world.get(target_id, Health) == Health(6, 10)


def test_apply_damage_intents_system_marks_dead_when_health_reaches_zero() -> None:
    world = make_world()
    target_id = add_entity(world, Position(0, 0), Health(3, 10))
    add_entity(world, Position(0, 0), Damage(4))
    _prepare(world)

    _resolve_damage(world)

    assert world.get(target_id, Health) == Health(0, 10)
    assert world.has(target_id, Dead)
    assert world.messages.get(EntityDied) == [EntityDied(target_id)]


def test_apply_damage_intents_system_applies_lethal_damage() -> None:
    world = make_world()
    target_id = add_entity(world, Position(0, 0), Health(10, 10))
    add_entity(world, Position(0, 0), LethalDamage())
    _prepare(world)

    _resolve_damage(world)

    assert world.get(target_id, Health) == Health(0, 10)
    assert world.has(target_id, Dead)


def test_apply_damage_intents_system_rejects_negative_damage_amount() -> None:
    world = make_world()
    add_entity(world, Position(0, 0), Health(10, 10))
    add_entity(world, Position(0, 0), Damage(-1))
    _prepare(world)

    with pytest.raises(ValueError, match="negative damage"):
        _resolve_damage(world)


def test_apply_damage_intents_system_consumes_immunity_to_block_damage() -> None:
    world = make_world()
    effect_id = add_entity(world, None, Immunity())
    target_id = add_entity(world, Position(0, 0), Health(10, 10), Status({effect_id}))
    add_entity(world, Position(0, 0), Damage(4))
    _prepare(world)

    _resolve_damage(world, mitigate=True)

    assert world.get(target_id, Health) == Health(10, 10)


def test_apply_damage_intents_system_detects_position_swaps_between_target_and_damager() -> (
    None
):
    world = make_world()
    target_id = add_entity(world, Position(1, 0), Health(10, 10))
    damager_id = add_entity(world, Position(0, 0), Damage(4))
    record_position_delta(world, target_id, Position(0, 0), Position(1, 0))
    record_position_delta(world, damager_id, Position(1, 0), Position(0, 0))
    _prepare(world)

    _resolve_damage(world)

    assert world.get(target_id, Health) == Health(6, 10)


def test_apply_damage_intents_system_does_not_apply_same_hit_twice_in_same_turn() -> (
    None
):
    world = make_world()
    target_id = add_entity(world, Position(0, 0), Health(10, 10))
    damager_id = add_entity(world, Position(0, 0), Damage(4))
    _prepare(world)

    _resolve_damage(world)
    _resolve_damage(world)

    assert world.get(target_id, Health) == Health(6, 10)
    assert world.resources.get(DamageHitPairs).hit_pairs == {(target_id, damager_id)}


def test_apply_damage_intents_system_ignores_missing_target_health() -> None:
    world = make_world()
    target_id = add_entity(world)
    damager_id = add_entity(world, None, Damage(3))
    world.intents.emit(DamageIntent(target_id, damager_id, amount=3))

    apply_damage_intents_system(world)

    assert not world.has(target_id, Dead)

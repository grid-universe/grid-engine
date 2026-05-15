from grid_universe.plugins.effect_immunity.components import Immunity
from grid_universe.plugins.status.components import TimeLimit, UsageLimit
from grid_universe.plugins.status.effects import first_effect, valid_effect
from grid_universe.plugins.status.intents import UseStatusEffectIntent
from grid_universe.plugins.status.resources import StatusEffectUses
from tests.plugins.helpers import add_entity, make_world


def test_valid_effect_rejects_expired_time_limit() -> None:
    world = make_world()
    effect_id = add_entity(world, None, Immunity(), TimeLimit(0))

    assert not valid_effect(world, effect_id)


def test_valid_effect_accounts_for_applied_and_pending_uses() -> None:
    world = make_world()
    effect_id = add_entity(world, None, Immunity(), UsageLimit(2))
    world.resources.get(StatusEffectUses).effect_ids.append(effect_id)
    world.intents.emit(UseStatusEffectIntent(effect_id=effect_id))

    assert not valid_effect(world, effect_id)


def test_first_effect_finds_matching_valid_effect() -> None:
    world = make_world()
    expired_id = add_entity(world, None, Immunity(), TimeLimit(0))
    active_id = add_entity(world, None, Immunity(), TimeLimit(1))

    assert first_effect(world, [expired_id, active_id], Immunity) == active_id


def test_first_effect_accepts_multiple_effect_types() -> None:
    world = make_world()
    active_id = add_entity(world, None, Immunity())

    assert first_effect(world, [active_id], (TimeLimit, Immunity)) == active_id

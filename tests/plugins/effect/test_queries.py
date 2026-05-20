from dataclasses import dataclass

from grid_universe.plugins.effect.components import TimeLimit, UsageLimit
from grid_universe.plugins.effect.intents import UseEffectIntent
from grid_universe.plugins.effect.queries import first_effect, valid_effect
from grid_universe.plugins.effect.resources import EffectUses
from tests.plugins.helpers import add_entity, make_world


@dataclass(frozen=True)
class SampleEffect:
    pass


def test_valid_effect_rejects_expired_time_limit() -> None:
    world = make_world()
    effect_id = add_entity(world, None, SampleEffect(), TimeLimit(0))

    assert not valid_effect(world, effect_id)


def test_valid_effect_accounts_for_applied_and_pending_uses() -> None:
    world = make_world()
    effect_id = add_entity(world, None, SampleEffect(), UsageLimit(2))
    world.resources.get(EffectUses).effect_ids.append(effect_id)
    world.intents.emit(UseEffectIntent(effect_id=effect_id))

    assert not valid_effect(world, effect_id)


def test_first_effect_finds_matching_valid_effect() -> None:
    world = make_world()
    expired_id = add_entity(world, None, SampleEffect(), TimeLimit(0))
    active_id = add_entity(world, None, SampleEffect(), TimeLimit(1))

    assert first_effect(world, [expired_id, active_id], SampleEffect) == active_id


def test_first_effect_accepts_multiple_effect_types() -> None:
    world = make_world()
    active_id = add_entity(world, None, SampleEffect())

    assert first_effect(world, [active_id], (TimeLimit, SampleEffect)) == active_id

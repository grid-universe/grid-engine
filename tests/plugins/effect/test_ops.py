from dataclasses import dataclass

from grid_universe.plugins.effect.ops import spawn_effect, use_effect
from grid_universe.plugins.effect.components import Status, TimeLimit, UsageLimit
from grid_universe.plugins.effect.intents import UseEffectIntent
from tests.plugins.helpers import add_entity, make_world


@dataclass(frozen=True)
class SampleEffect:
    pass


def test_spawn_effect_copies_limit_components_from_source() -> None:
    world = make_world()
    source_id = add_entity(world, None, TimeLimit(2), UsageLimit(3))

    effect_id = spawn_effect(world, source_id, SampleEffect())
    world.commands.apply()

    assert effect_id != source_id
    assert world.get(effect_id, SampleEffect) == SampleEffect()
    assert world.get(effect_id, TimeLimit) == TimeLimit(2)
    assert world.get(effect_id, UsageLimit) == UsageLimit(3)


def test_use_effect_emits_use_intent_for_first_matching_effect() -> None:
    world = make_world()
    effect_id = add_entity(world, None, SampleEffect())

    used_id = use_effect(world, Status({effect_id}), SampleEffect)

    assert used_id == effect_id
    assert world.intents.get(UseEffectIntent) == [UseEffectIntent(effect_id)]

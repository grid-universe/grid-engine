from grid_universe.plugins.effect_immunity.components import Immunity
from grid_universe.plugins.status.components import Status
from grid_universe.plugins.status.intents import UseStatusEffectIntent
from grid_universe.plugins.status.usage import use_status_effect
from tests.plugins.helpers import add_entity, make_world


def test_use_status_effect_emits_use_intent_for_first_matching_effect() -> None:
    world = make_world()
    effect_id = add_entity(world, None, Immunity())

    used_id = use_status_effect(world, Status({effect_id}), Immunity)

    assert used_id == effect_id
    assert world.intents.get(UseStatusEffectIntent) == [
        UseStatusEffectIntent(effect_id)
    ]

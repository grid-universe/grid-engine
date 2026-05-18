from grid_universe.plugins.effect.intents import (
    GrantEffectIntent,
    UseEffectIntent,
)


def test_grant_status_effect_intent_targets_holder_and_effect() -> None:
    intent = GrantEffectIntent(entity_id=1, effect_id=2)

    assert intent.entity_id == 1
    assert intent.effect_id == 2


def test_use_effect_intent_targets_effect() -> None:
    intent = UseEffectIntent(effect_id=2)

    assert intent.effect_id == 2

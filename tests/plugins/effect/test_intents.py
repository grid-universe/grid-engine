from grid_universe.plugins.effect.intents import (
    GrantEffectIntent,
    UseEffectIntent,
)


def test_grant_status_effect_intent_targets_holder_source_and_components() -> None:
    effect = object()
    intent = GrantEffectIntent(entity_id=1, source_id=2, components=(effect,))

    assert intent.entity_id == 1
    assert intent.source_id == 2
    assert intent.components == (effect,)


def test_use_effect_intent_targets_effect() -> None:
    intent = UseEffectIntent(effect_id=2)

    assert intent.effect_id == 2

from grid_universe.plugins.damage.intents import DamageIntent, MitigateDamageIntent


def test_damage_intent_defaults_to_non_lethal() -> None:
    intent = DamageIntent(target_id=1, damager_id=2, amount=3)

    assert intent.target_id == 1
    assert intent.damager_id == 2
    assert intent.amount == 3
    assert not intent.lethal


def test_mitigate_damage_intent_targets_hit_pair() -> None:
    intent = MitigateDamageIntent(target_id=1, damager_id=2)

    assert intent.target_id == 1
    assert intent.damager_id == 2

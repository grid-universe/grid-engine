from grid_universe.plugins.damage.resources import DamageHit, DamageHitPairs


def test_damage_hits_default_to_independent_empty_sets() -> None:
    first = DamageHitPairs()
    second = DamageHitPairs()
    hit: DamageHit = (1, 2)

    first.hit_pairs.add(hit)

    assert first.hit_pairs == {hit}
    assert second.hit_pairs == set()

from dataclasses import FrozenInstanceError

import pytest

from grid_universe.plugins.damage.components import Damage, Dead, Health, LethalDamage


def test_damage_components_store_expected_values() -> None:
    assert Damage(3).amount == 3
    assert Health(current=2, max=5).current == 2
    assert Health(current=2, max=5).max == 5
    assert LethalDamage() == LethalDamage()
    assert Dead() == Dead()


def test_damage_components_are_frozen() -> None:
    health = Health(current=2, max=5)

    with pytest.raises(FrozenInstanceError):
        health.current = 1

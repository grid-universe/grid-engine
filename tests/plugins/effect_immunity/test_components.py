from dataclasses import FrozenInstanceError

import pytest

from grid_universe.plugins.effect_immunity.components import GrantsImmunity, Immunity


def test_grants_immunity_is_frozen_marker_component() -> None:
    grant = GrantsImmunity()

    with pytest.raises(FrozenInstanceError):
        grant.value = True


def test_immunity_is_frozen_marker_component() -> None:
    immunity = Immunity()

    with pytest.raises(FrozenInstanceError):
        immunity.value = True

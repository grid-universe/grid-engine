from dataclasses import FrozenInstanceError

import pytest

from grid_universe.plugins.effect_phasing.components import GrantsPhasing, Phasing


def test_grants_phasing_is_frozen_marker_component() -> None:
    grant = GrantsPhasing()

    with pytest.raises(FrozenInstanceError):
        grant.value = True


def test_phasing_is_frozen_marker_component() -> None:
    phasing = Phasing()

    with pytest.raises(FrozenInstanceError):
        phasing.value = True

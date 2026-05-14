from dataclasses import FrozenInstanceError

import pytest

from grid_universe.plugins.portal.components import Portal


def test_portal_stores_pair_entity() -> None:
    assert Portal(pair_entity=7).pair_entity == 7


def test_portal_is_frozen() -> None:
    portal = Portal(pair_entity=7)

    with pytest.raises(FrozenInstanceError):
        portal.pair_entity = 8

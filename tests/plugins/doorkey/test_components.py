from dataclasses import FrozenInstanceError

import pytest

from grid_universe.plugins.doorkey.components import Key, Locked


def test_doorkey_components_store_key_ids() -> None:
    assert Key("red").key_id == "red"
    assert Locked().key_id == ""
    assert Locked("blue").key_id == "blue"


def test_doorkey_components_are_frozen() -> None:
    key = Key("red")

    with pytest.raises(FrozenInstanceError):
        key.key_id = "blue"

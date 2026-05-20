from dataclasses import FrozenInstanceError

import pytest

from grid_engine.plugins.overlap.components import Body


def test_body_component_is_frozen_marker() -> None:
    body = Body()

    with pytest.raises(FrozenInstanceError):
        body.value = True

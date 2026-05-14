from dataclasses import FrozenInstanceError

import pytest

from grid_universe.plugins.agent.components import Agent


def test_agent_is_frozen_marker_component() -> None:
    agent = Agent()

    with pytest.raises(FrozenInstanceError):
        agent.marker = True

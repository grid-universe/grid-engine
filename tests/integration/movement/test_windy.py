import pytest

from grid_universe.env import Action
from grid_universe.gridstate.factories import (
    create_agent,
    create_exit,
    create_wall,
)

from tests.integration.helpers import (
    grid,
    position_of,
    step_agent,
    terminal_state,
    world_from,
)


class DummyWindRng:
    def random(self) -> float:
        return 0.1

    def choice(self, *_: object) -> tuple[int, int]:
        return (1, 0)


def test_windy_random_drift_and_blocking(monkeypatch: pytest.MonkeyPatch) -> None:
    import random

    monkeypatch.setattr(random, "Random", lambda *_args, **_kwargs: DummyWindRng())
    gridstate = grid(4, 4, movement="windy")
    agent = create_agent()
    gridstate.add((1, 1), agent)

    world = step_agent(world_from(gridstate), agent, Action.DOWN)

    assert position_of(world, agent) == (2, 2)

    gridstate = grid(4, 4, movement="windy")
    agent = create_agent()
    wall = create_wall()
    gridstate.add((1, 1), agent)
    gridstate.add((2, 2), wall)

    world = step_agent(world_from(gridstate), agent, Action.DOWN)

    assert position_of(world, agent) == (1, 2)


def test_windy_terminal_behavior_uses_drift_position(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import random

    monkeypatch.setattr(random, "Random", lambda *_args, **_kwargs: DummyWindRng())
    gridstate = grid(4, 4, movement="windy", objectives=("exit",))
    agent = create_agent()
    exit_tile = create_exit()
    gridstate.add((1, 1), agent)
    gridstate.add((2, 2), exit_tile)

    world = step_agent(world_from(gridstate), agent, Action.DOWN)

    assert position_of(world, agent) == (2, 2)
    assert terminal_state(world).win

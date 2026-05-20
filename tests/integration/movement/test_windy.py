import pytest

from grid_universe.env import Action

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
    builder = grid(4, 4, movement="windy")
    agent = builder.add_agent((1, 1)).last_entity_id

    world = step_agent(world_from(builder), agent, Action.DOWN)

    assert position_of(world, agent) == (2, 2)

    builder = grid(4, 4, movement="windy")
    agent = builder.add_agent((1, 1)).last_entity_id
    builder.add_wall((2, 2))

    world = step_agent(world_from(builder), agent, Action.DOWN)

    assert position_of(world, agent) == (1, 2)


def test_windy_terminal_behavior_uses_drift_position(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import random

    monkeypatch.setattr(random, "Random", lambda *_args, **_kwargs: DummyWindRng())
    builder = grid(4, 4, movement="windy", objectives=("exit",))
    agent = builder.add_agent((1, 1)).last_entity_id
    builder.add_exit((2, 2))

    world = step_agent(world_from(builder), agent, Action.DOWN)

    assert position_of(world, agent) == (2, 2)
    assert terminal_state(world).win

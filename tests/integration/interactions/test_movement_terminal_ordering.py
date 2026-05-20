import pytest

from grid_universe.env import Action

from tests.integration.helpers import (
    grid,
    position_of,
    step_agent,
    terminal_state,
    world_from,
)


def test_exit_win_and_lethal_hazard_loss_still_resolve_after_movement() -> None:
    builder = grid(3, 2, objectives=("exit",))
    winner = builder.add_agent((0, 0)).last_entity_id
    builder.add_exit((1, 0))

    world = step_agent(world_from(builder), winner, Action.RIGHT)

    assert terminal_state(world).win

    builder = grid(3, 2, objectives=("collect", "exit"))
    doomed = builder.add_agent((0, 0), health=1).last_entity_id
    builder.add_hazard((1, 0), "lava", damage=0, lethal=True)

    world = step_agent(world_from(builder), doomed, Action.RIGHT)

    assert terminal_state(world).lose


def test_lethal_hazard_on_windy_drift_uses_final_position(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    class DummyRng:
        def random(self) -> float:
            return 0.1

        def choice(self, *_: object) -> tuple[int, int]:
            return (1, 0)

    import random

    monkeypatch.setattr(random, "Random", lambda *_args, **_kwargs: DummyRng())
    builder = grid(3, 3, movement="windy", objectives=("collect", "exit"))
    agent = builder.add_agent((1, 1), health=1).last_entity_id
    builder.add_hazard((2, 2), "lava", damage=0, lethal=True)

    world = step_agent(world_from(builder), agent, Action.DOWN)

    assert position_of(world, agent) == (2, 2)
    assert terminal_state(world).lose


def test_terminal_win_cancels_remaining_speed_boost_movement() -> None:
    builder = grid(3, 1, objectives=("exit",))
    agent = builder.add_agent((0, 0)).last_entity_id
    builder.add_speed_boost((0, 0), move_budget=2, usage=1)
    builder.add_exit((1, 0))

    world = step_agent(world_from(builder), agent, Action.PICK_UP)
    world = step_agent(world, agent, Action.RIGHT)

    assert position_of(world, agent) == (1, 0)
    assert terminal_state(world).win

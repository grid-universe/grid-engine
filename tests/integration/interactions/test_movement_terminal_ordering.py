import pytest

from grid_universe.env import Action
from grid_universe.gridstate.factories import (
    create_agent,
    create_exit,
    create_hazard,
    create_speed_boost_effect,
)

from tests.integration.helpers import (
    grid,
    position_of,
    step_agent,
    terminal_state,
    world_from,
)


def test_exit_win_and_lethal_hazard_loss_still_resolve_after_movement() -> None:
    gridstate = grid(3, 2, objectives=("exit",))
    winner = create_agent()
    exit_tile = create_exit()
    gridstate.add((0, 0), winner)
    gridstate.add((1, 0), exit_tile)

    world = step_agent(world_from(gridstate), winner, Action.RIGHT)

    assert terminal_state(world).win

    gridstate = grid(3, 2, objectives=("collect", "exit"))
    doomed = create_agent(health=1)
    hazard = create_hazard("lava", damage=0, lethal=True)
    gridstate.add((0, 0), doomed)
    gridstate.add((1, 0), hazard)

    world = step_agent(world_from(gridstate), doomed, Action.RIGHT)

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
    gridstate = grid(3, 3, movement="windy", objectives=("collect", "exit"))
    agent = create_agent(health=1)
    hazard = create_hazard("lava", damage=0, lethal=True)
    gridstate.add((1, 1), agent)
    gridstate.add((2, 2), hazard)

    world = step_agent(world_from(gridstate), agent, Action.DOWN)

    assert position_of(world, agent) == (2, 2)
    assert terminal_state(world).lose


def test_terminal_win_cancels_remaining_speed_boost_movement() -> None:
    gridstate = grid(3, 1, objectives=("exit",))
    agent = create_agent()
    speed_boost = create_speed_boost_effect(move_budget=2, usage=1)
    exit_tile = create_exit()
    gridstate.add((0, 0), agent)
    gridstate.add((0, 0), speed_boost)
    gridstate.add((1, 0), exit_tile)

    world = step_agent(world_from(gridstate), agent, Action.PICK_UP)
    world = step_agent(world, agent, Action.RIGHT)

    assert position_of(world, agent) == (1, 0)
    assert terminal_state(world).win

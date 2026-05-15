import pytest

from grid_universe.actions import Action
from grid_universe.grid.factories import create_agent
from grid_universe.grid.gridstate import GridState
from grid_universe.grid.step import step


def _entity_position(gridstate: GridState, entity_id: int) -> tuple[int, int] | None:
    for x in range(gridstate.width):
        for y in range(gridstate.height):
            if any(obj.entity_id == entity_id for obj in gridstate.grid[x][y]):
                return x, y
    return None


def test_grid_step_wait_advances_turn_without_moving_agent() -> None:
    gridstate = GridState(3, 3, movement="cardinal", objective="exit")
    agent = create_agent()
    agent.entity_id = 1
    gridstate.add((1, 1), agent)

    stepped = step(gridstate, Action.WAIT)

    assert stepped.turn == 1
    assert _entity_position(stepped, 1) == (1, 1)


def test_grid_step_uses_explicit_agent_id() -> None:
    gridstate = GridState(3, 1, movement="cardinal", objective="exit")
    first_agent = create_agent()
    second_agent = create_agent()
    first_agent.entity_id = 1
    second_agent.entity_id = 2
    gridstate.add((0, 0), first_agent)
    gridstate.add((2, 0), second_agent)

    stepped = step(gridstate, Action.LEFT, agent_id=2)

    assert _entity_position(stepped, 1) == (0, 0)
    assert _entity_position(stepped, 2) == (1, 0)


def test_grid_step_requires_an_agent_when_agent_id_is_omitted() -> None:
    gridstate = GridState(3, 3, movement="cardinal", objective="exit")

    with pytest.raises(StopIteration):
        step(gridstate, Action.RIGHT)


def test_grid_step_does_not_mutate_input_grid_layout() -> None:
    gridstate = GridState(3, 1, movement="cardinal", objective="exit")
    agent = create_agent()
    agent.entity_id = 1
    gridstate.add((0, 0), agent)

    stepped = step(gridstate, Action.RIGHT)

    assert _entity_position(gridstate, 1) == (0, 0)
    assert _entity_position(stepped, 1) == (1, 0)

from grid_universe.env import Action
from grid_universe.gridstate.factories import (
    create_agent,
    create_exit,
    create_hazard,
    create_wall,
)

from tests.integration.helpers import (
    grid,
    position_of,
    step_agent,
    terminal_state,
    world_from,
)


def test_gravity_moves_then_falls_until_blocked() -> None:
    gridstate = grid(5, 5, movement="gravity")
    agent = create_agent()
    floor = create_wall()
    gridstate.add((1, 1), agent)
    gridstate.add((2, 4), floor)

    world = step_agent(world_from(gridstate), agent, Action.RIGHT)

    assert position_of(world, agent) == (2, 3)


def test_gravity_terminal_behavior_uses_fall_position() -> None:
    gridstate = grid(5, 5, movement="gravity", objectives=("exit",))
    agent = create_agent()
    exit_tile = create_exit()
    gridstate.add((1, 1), agent)
    gridstate.add((2, 4), exit_tile)

    world = step_agent(world_from(gridstate), agent, Action.RIGHT)

    assert position_of(world, agent) == (2, 4)
    assert terminal_state(world).win


def test_gravity_stops_at_bottom_and_loses_on_fall_hazard() -> None:
    gridstate = grid(5, 5, movement="gravity")
    agent = create_agent()
    gridstate.add((1, 1), agent)

    world = step_agent(world_from(gridstate), agent, Action.DOWN)

    assert position_of(world, agent) == (1, 4)

    gridstate = grid(5, 5, movement="gravity", objectives=("collect", "exit"))
    agent = create_agent(health=1)
    hazard = create_hazard("lava", damage=0, lethal=True)
    gridstate.add((1, 1), agent)
    gridstate.add((1, 4), hazard)

    world = step_agent(world_from(gridstate), agent, Action.DOWN)

    assert position_of(world, agent) == (1, 4)
    assert terminal_state(world).lose

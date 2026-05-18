from grid_universe.env import Action
from grid_universe.gridstate.factories import (
    create_agent,
    create_box,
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


def test_slippery_slides_until_blocked_or_edge() -> None:
    gridstate = grid(5, 3, movement="slippery")
    agent = create_agent()
    wall = create_wall()
    gridstate.add((1, 1), agent)
    gridstate.add((4, 1), wall)

    world = step_agent(world_from(gridstate), agent, Action.RIGHT)

    assert position_of(world, agent) == (3, 1)

    gridstate = grid(5, 3, movement="slippery")
    agent = create_agent()
    gridstate.add((1, 1), agent)

    world = step_agent(world_from(gridstate), agent, Action.RIGHT)

    assert position_of(world, agent) == (4, 1)


def test_slippery_terminal_behavior_uses_final_slide_position() -> None:
    gridstate = grid(5, 3, movement="slippery", objectives=("exit",))
    agent = create_agent()
    exit_tile = create_exit()
    gridstate.add((1, 1), agent)
    gridstate.add((4, 1), exit_tile)

    world = step_agent(world_from(gridstate), agent, Action.RIGHT)

    assert position_of(world, agent) == (4, 1)
    assert terminal_state(world).win


def test_slippery_pushes_box_then_continues_sliding() -> None:
    gridstate = grid(5, 3, movement="slippery")
    agent = create_agent()
    box = create_box()
    gridstate.add((1, 1), agent)
    gridstate.add((2, 1), box)

    world = step_agent(world_from(gridstate), agent, Action.RIGHT)

    assert position_of(world, agent) == (3, 1)
    assert position_of(world, box) == (4, 1)


def test_slippery_lethal_hazard_uses_final_slide_position() -> None:
    gridstate = grid(5, 3, movement="slippery", objectives=("collect", "exit"))
    agent = create_agent(health=1)
    hazard = create_hazard("lava", damage=0, lethal=True)
    gridstate.add((1, 1), agent)
    gridstate.add((4, 1), hazard)

    world = step_agent(world_from(gridstate), agent, Action.RIGHT)

    assert position_of(world, agent) == (4, 1)
    assert terminal_state(world).lose

from grid_universe.env import Action
from grid_universe.gridstate.factories import (
    create_agent,
    create_exit,
    create_hazard,
)

from tests.integration.helpers import grid, step_agent, terminal_state, world_from


def test_lethal_damage_overrides_exit_win_on_same_step() -> None:
    gridstate = grid(3, 1, objectives=("exit",))
    agent = create_agent(health=1)
    exit_tile = create_exit()
    hazard = create_hazard("lava", damage=0, lethal=True)
    gridstate.add((0, 0), agent)
    gridstate.add((1, 0), exit_tile)
    gridstate.add((1, 0), hazard)

    world = step_agent(world_from(gridstate), agent, Action.RIGHT)

    assert terminal_state(world).lose
    assert not terminal_state(world).win

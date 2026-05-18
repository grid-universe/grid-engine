from grid_universe.env import Action
from grid_universe.gridstate.factories import (
    create_agent,
    create_core,
    create_exit,
)

from tests.integration.helpers import (
    entity_id,
    grid,
    inventory_of,
    position_of,
    score_of,
    step_agent,
    terminal_state,
    world_from,
)


def test_pickup_required_item_updates_collect_objective() -> None:
    gridstate = grid(3, 3, objectives=("collect",))
    agent = create_agent()
    core = create_core(reward=50, required=True)
    gridstate.add((1, 1), agent)
    gridstate.add((1, 1), core)

    world = step_agent(world_from(gridstate), agent, Action.PICK_UP)

    assert position_of(world, core) is None
    assert entity_id(core) in inventory_of(world, agent)
    assert score_of(world) == 50
    assert terminal_state(world).win


def test_collect_and_exit_objectives_require_collection_before_exit() -> None:
    gridstate = grid(4, 1, objectives=("collect", "exit"))
    agent = create_agent()
    core = create_core(required=True)
    exit_tile = create_exit()
    gridstate.add((0, 0), agent)
    gridstate.add((1, 0), core)
    gridstate.add((3, 0), exit_tile)

    world = world_from(gridstate)
    world = step_agent(world, agent, Action.RIGHT)

    assert not terminal_state(world).win

    world = step_agent(world, agent, Action.PICK_UP)
    world = step_agent(world, agent, Action.RIGHT)
    world = step_agent(world, agent, Action.RIGHT)

    assert terminal_state(world).win

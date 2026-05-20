from grid_universe.env import Action

from tests.integration.helpers import (
    grid,
    inventory_of,
    position_of,
    score_of,
    step_agent,
    terminal_state,
    world_from,
)


def test_pickup_required_item_updates_collect_objective() -> None:
    builder = grid(3, 3, objectives=("collect",))
    agent = builder.add_agent((1, 1)).last_entity_id
    core = builder.add_core((1, 1), reward=50, required=True).last_entity_id

    world = step_agent(world_from(builder), agent, Action.PICK_UP)

    assert position_of(world, core) is None
    assert core in inventory_of(world, agent)
    assert score_of(world) == 50
    assert terminal_state(world).win


def test_collect_and_exit_objectives_require_collection_before_exit() -> None:
    builder = grid(4, 1, objectives=("collect", "exit"))
    agent = builder.add_agent((0, 0)).last_entity_id
    builder.add_core((1, 0), required=True)
    builder.add_exit((3, 0))

    world = world_from(builder)
    world = step_agent(world, agent, Action.RIGHT)

    assert not terminal_state(world).win

    world = step_agent(world, agent, Action.PICK_UP)
    world = step_agent(world, agent, Action.RIGHT)
    world = step_agent(world, agent, Action.RIGHT)

    assert terminal_state(world).win

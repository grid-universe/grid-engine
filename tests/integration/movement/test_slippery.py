from grid_universe.env import Action

from tests.integration.helpers import (
    grid,
    position_of,
    step_agent,
    terminal_state,
    world_from,
)


def test_slippery_slides_until_blocked_or_edge() -> None:
    builder = grid(5, 3, movement="slippery")
    agent = builder.add_agent((1, 1)).last_entity_id
    builder.add_wall((4, 1))

    world = step_agent(world_from(builder), agent, Action.RIGHT)

    assert position_of(world, agent) == (3, 1)

    builder = grid(5, 3, movement="slippery")
    agent = builder.add_agent((1, 1)).last_entity_id

    world = step_agent(world_from(builder), agent, Action.RIGHT)

    assert position_of(world, agent) == (4, 1)


def test_slippery_terminal_behavior_uses_final_slide_position() -> None:
    builder = grid(5, 3, movement="slippery", objectives=("exit",))
    agent = builder.add_agent((1, 1)).last_entity_id
    builder.add_exit((4, 1))

    world = step_agent(world_from(builder), agent, Action.RIGHT)

    assert position_of(world, agent) == (4, 1)
    assert terminal_state(world).win


def test_slippery_pushes_box_then_continues_sliding() -> None:
    builder = grid(5, 3, movement="slippery")
    agent = builder.add_agent((1, 1)).last_entity_id
    box = builder.add_box((2, 1)).last_entity_id

    world = step_agent(world_from(builder), agent, Action.RIGHT)

    assert position_of(world, agent) == (3, 1)
    assert position_of(world, box) == (4, 1)


def test_slippery_lethal_hazard_uses_final_slide_position() -> None:
    builder = grid(5, 3, movement="slippery", objectives=("collect", "exit"))
    agent = builder.add_agent((1, 1), health=1).last_entity_id
    builder.add_hazard((4, 1), "lava", damage=0, lethal=True)

    world = step_agent(world_from(builder), agent, Action.RIGHT)

    assert position_of(world, agent) == (4, 1)
    assert terminal_state(world).lose

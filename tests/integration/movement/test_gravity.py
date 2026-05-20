from grid_universe.env import Action

from tests.integration.helpers import (
    grid,
    position_of,
    step_agent,
    terminal_state,
    world_from,
)


def test_gravity_moves_then_falls_until_blocked() -> None:
    builder = grid(5, 5, movement="gravity")
    agent = builder.add_agent((1, 1)).last_entity_id
    builder.add_wall((2, 4))

    world = step_agent(world_from(builder), agent, Action.RIGHT)

    assert position_of(world, agent) == (2, 3)


def test_gravity_terminal_behavior_uses_fall_position() -> None:
    builder = grid(5, 5, movement="gravity", objectives=("exit",))
    agent = builder.add_agent((1, 1)).last_entity_id
    builder.add_exit((2, 4))

    world = step_agent(world_from(builder), agent, Action.RIGHT)

    assert position_of(world, agent) == (2, 4)
    assert terminal_state(world).win


def test_gravity_stops_at_bottom_and_loses_on_fall_hazard() -> None:
    builder = grid(5, 5, movement="gravity")
    agent = builder.add_agent((1, 1)).last_entity_id

    world = step_agent(world_from(builder), agent, Action.DOWN)

    assert position_of(world, agent) == (1, 4)

    builder = grid(5, 5, movement="gravity", objectives=("collect", "exit"))
    agent = builder.add_agent((1, 1), health=1).last_entity_id
    builder.add_hazard((1, 4), "lava", damage=0, lethal=True)

    world = step_agent(world_from(builder), agent, Action.DOWN)

    assert position_of(world, agent) == (1, 4)
    assert terminal_state(world).lose

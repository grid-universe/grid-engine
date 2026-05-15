from grid_universe.plugins.ai_path_chase.components import PathChase
from grid_universe.plugins.ai_path_chase.systems import path_chase_system
from grid_universe.plugins.blocking.components import Blocking
from grid_universe.plugins.movement.intents import MoveIntent
from grid_universe.plugins.position.components import Position
from tests.plugins.helpers import add_entity, make_world


def test_path_chase_system_astar_avoids_blocking_tiles() -> None:
    world = make_world(width=4, height=3)
    target_id = add_entity(world, Position(3, 1))
    chaser_id = add_entity(world, Position(1, 1), PathChase(target=target_id))
    add_entity(world, Position(2, 1), Blocking())

    path_chase_system(world)

    assert world.intents.get(MoveIntent) == [MoveIntent(chaser_id, Position(1, 2))]


def test_path_chase_system_does_nothing_without_target_position() -> None:
    world = make_world(width=4, height=3)
    add_entity(world, Position(1, 1), PathChase(target=99))

    path_chase_system(world)

    assert world.intents.get(MoveIntent) == []


def test_path_chase_system_does_nothing_without_target() -> None:
    world = make_world(width=4, height=3)
    add_entity(world, Position(1, 1), PathChase())

    path_chase_system(world)

    assert world.intents.get(MoveIntent) == []


def test_path_chase_system_stays_put_when_already_at_target() -> None:
    world = make_world(width=4, height=3)
    target_id = add_entity(world, Position(1, 1))
    chaser_id = add_entity(world, Position(1, 1), PathChase(target=target_id))

    path_chase_system(world)

    assert world.intents.get(MoveIntent) == [MoveIntent(chaser_id, Position(1, 1))]


def test_path_chase_system_stays_put_when_goal_is_unreachable() -> None:
    world = make_world(width=3, height=3)
    target_id = add_entity(world, Position(2, 2))
    chaser_id = add_entity(world, Position(0, 0), PathChase(target=target_id))
    add_entity(world, Position(1, 0), Blocking())
    add_entity(world, Position(0, 1), Blocking())

    path_chase_system(world)

    assert world.intents.get(MoveIntent) == [MoveIntent(chaser_id, Position(0, 0))]

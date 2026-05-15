from grid_universe.plugins.ai_greedy_chase.components import GreedyChase
from grid_universe.plugins.ai_greedy_chase.systems import greedy_chase_system
from grid_universe.plugins.movement.intents import MoveIntent
from grid_universe.plugins.position.components import Position
from tests.plugins.helpers import add_entity, make_world


def test_greedy_chase_system_emits_greedy_step_toward_target() -> None:
    world = make_world(width=5, height=3)
    target_id = add_entity(world, Position(1, 1))
    chaser_id = add_entity(world, Position(3, 1), GreedyChase(target=target_id))

    greedy_chase_system(world)

    assert world.intents.get(MoveIntent) == [MoveIntent(chaser_id, Position(2, 1))]


def test_greedy_chase_system_does_nothing_without_target_position() -> None:
    world = make_world(width=4, height=3)
    add_entity(world, Position(1, 1), GreedyChase(target=99))

    greedy_chase_system(world)

    assert world.intents.get(MoveIntent) == []


def test_greedy_chase_system_does_nothing_without_target() -> None:
    world = make_world(width=4, height=3)
    add_entity(world, Position(1, 1), GreedyChase())

    greedy_chase_system(world)

    assert world.intents.get(MoveIntent) == []

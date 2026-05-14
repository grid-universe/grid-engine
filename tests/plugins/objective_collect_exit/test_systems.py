from grid_universe.plugins.agent.components import Agent
from grid_universe.plugins.objective_collect.components import Required
from grid_universe.plugins.objective_collect_exit.resources import (
    CollectExitObjectiveState,
)
from grid_universe.plugins.objective_collect_exit.systems import (
    evaluate_collect_exit_objective_system,
)
from grid_universe.plugins.objective_exit.components import Exit
from grid_universe.plugins.overlap.systems import detect_overlap_system
from grid_universe.plugins.pickup.events import ItemCollected
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.terminal.intents import WinIntent
from tests.plugins.helpers import add_entity, make_world


def test_collect_exit_requires_collection_and_current_exit_overlap() -> None:
    world = make_world()
    world.resources.set(
        CollectExitObjectiveState, CollectExitObjectiveState(enabled=True)
    )
    add_entity(world, Position(0, 0), Agent())
    add_entity(world, Position(0, 0), Exit())
    item_id = add_entity(world, None, Required())
    world.events.emit(ItemCollected(collector_id=1, item_id=item_id))
    detect_overlap_system(world)

    evaluate_collect_exit_objective_system(world)

    assert world.intents.get(WinIntent) == [WinIntent()]


def test_collect_exit_does_not_persist_exit_satisfaction() -> None:
    world = make_world()
    world.resources.set(
        CollectExitObjectiveState, CollectExitObjectiveState(enabled=True)
    )
    add_entity(world, Position(0, 0), Agent())
    add_entity(world, Position(0, 0), Exit())
    item_id = add_entity(world, None, Required())
    detect_overlap_system(world)
    evaluate_collect_exit_objective_system(world)
    assert world.intents.get(WinIntent) == []
    world.events.clear()

    world.events.emit(ItemCollected(collector_id=1, item_id=item_id))
    evaluate_collect_exit_objective_system(world)

    assert world.intents.get(WinIntent) == []

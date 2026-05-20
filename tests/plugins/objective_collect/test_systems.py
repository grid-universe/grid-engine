from grid_universe.plugins.objective_collect.components import Required
from grid_universe.plugins.objective_collect.resources import CollectObjectiveState
from grid_universe.plugins.objective_collect.systems import (
    evaluate_collect_objective_system,
)
from grid_universe.plugins.pickup.messages import ItemCollected
from tests.plugins.helpers import add_entity, make_world


def test_collect_objective_completes_when_all_required_items_are_collected() -> None:
    world = make_world()
    world.resources.set(CollectObjectiveState, CollectObjectiveState(enabled=True))
    item_id = add_entity(world, None, Required())
    world.messages.emit(ItemCollected(collector_id=1, item_id=item_id))

    evaluate_collect_objective_system(world)

    assert world.resources.get(CollectObjectiveState).satisfied


def test_collect_objective_waits_for_remaining_required_items() -> None:
    world = make_world()
    world.resources.set(CollectObjectiveState, CollectObjectiveState(enabled=True))
    item_id = add_entity(world, None, Required())
    add_entity(world, None, Required())
    world.messages.emit(ItemCollected(collector_id=1, item_id=item_id))

    evaluate_collect_objective_system(world)

    assert not world.resources.get(CollectObjectiveState).satisfied


def test_collect_objective_ignores_non_required_collected_items() -> None:
    world = make_world()
    world.resources.set(CollectObjectiveState, CollectObjectiveState(enabled=True))
    required_id = add_entity(world, None, Required())
    optional_id = add_entity(world)
    world.messages.emit(ItemCollected(collector_id=1, item_id=optional_id))

    evaluate_collect_objective_system(world)

    assert world.resources.get(CollectObjectiveState).collected_ids == set()
    assert required_id not in world.resources.get(CollectObjectiveState).collected_ids
    assert not world.resources.get(CollectObjectiveState).satisfied

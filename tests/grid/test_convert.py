import pytest

from grid_universe.grid.convert import to_world
from grid_universe.grid.entity import Entity
from grid_universe.grid.gridstate import GridState
from grid_universe.plugins.agent.components import Agent
from grid_universe.plugins.inventory.components import Inventory
from grid_universe.plugins.pickup.components import Collectible
from grid_universe.plugins.position.components import Position


def test_to_world_allocates_missing_grid_entity_ids() -> None:
    gridstate = GridState(2, 1, movement="cardinal", objective="exit")
    agent = Entity(agent=Agent())
    gridstate.add((0, 0), agent)

    world = to_world(gridstate)

    assert agent.entity_id == 1
    assert world.get(agent.entity_id, Agent) == Agent()
    assert world.get(agent.entity_id, Position) == Position(0, 0)


def test_to_world_preserves_explicit_grid_entity_ids() -> None:
    gridstate = GridState(2, 1, movement="cardinal", objective="exit")
    explicit = Entity(entity_id=7, agent=Agent())
    automatic = Entity()
    gridstate.add((0, 0), explicit)
    gridstate.add((1, 0), automatic)

    world = to_world(gridstate)

    assert explicit.entity_id == 7
    assert automatic.entity_id == 8
    assert world.get(7, Position) == Position(0, 0)
    assert world.get(8, Position) == Position(1, 0)


def test_to_world_rejects_duplicate_explicit_grid_entity_ids() -> None:
    gridstate = GridState(2, 1, movement="cardinal", objective="exit")
    gridstate.add((0, 0), Entity(entity_id=3))
    gridstate.add((1, 0), Entity(entity_id=3))

    with pytest.raises(ValueError, match="Duplicate EntityID 3"):
        to_world(gridstate)


def test_to_world_rejects_same_grid_entity_placed_twice() -> None:
    gridstate = GridState(2, 1, movement="cardinal", objective="exit")
    entity = Entity()
    gridstate.add((0, 0), entity)
    gridstate.add((1, 0), entity)

    with pytest.raises(ValueError, match="Duplicate EntityID"):
        to_world(gridstate)


def test_to_world_allocates_nested_inventory_entities() -> None:
    gridstate = GridState(1, 1, movement="cardinal", objective="exit")
    item = Entity(collectible=Collectible())
    holder = Entity(inventory=Inventory(set()), inventory_list=[item])
    gridstate.add((0, 0), holder)

    world = to_world(gridstate)

    assert holder.entity_id == 1
    assert item.entity_id == 2
    assert world.get(holder.entity_id, Inventory) == Inventory({2})
    assert world.get(item.entity_id, Collectible) == Collectible()

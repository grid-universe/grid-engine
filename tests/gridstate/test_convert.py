import pytest

from grid_universe.gridstate.convert import to_world
from grid_universe.gridstate.convert import from_world
from grid_universe.gridstate.entity import Entity
from grid_universe.gridstate.factories import (
    create_agent,
    create_coin,
    create_core,
    create_door,
    create_key,
    create_monster,
    create_portal,
    create_wall,
)
from grid_universe.gridstate.gridstate import GridState
from grid_universe.plugins.agent.components import Agent
from grid_universe.plugins.effect_phasing.components import Phasing
from grid_universe.plugins.inventory.components import Inventory
from grid_universe.plugins.pickup.components import Collectible
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.effect.components import TimeLimit


def test_to_world_allocates_missing_grid_entity_ids() -> None:
    gridstate = GridState(2, 1, movement="cardinal", objectives=("exit",))
    agent = Entity(agent=Agent())
    gridstate.add((0, 0), agent)

    world = to_world(gridstate)

    assert agent.entity_id == 1
    assert world.get(agent.entity_id, Agent) == Agent()
    assert world.get(agent.entity_id, Position) == Position(0, 0)


def test_to_world_preserves_explicit_grid_entity_ids() -> None:
    gridstate = GridState(2, 1, movement="cardinal", objectives=("exit",))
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
    gridstate = GridState(2, 1, movement="cardinal", objectives=("exit",))
    gridstate.add((0, 0), Entity(entity_id=3))
    gridstate.add((1, 0), Entity(entity_id=3))

    with pytest.raises(ValueError, match="Duplicate EntityID 3"):
        to_world(gridstate)


def test_to_world_rejects_same_grid_entity_placed_twice() -> None:
    gridstate = GridState(2, 1, movement="cardinal", objectives=("exit",))
    entity = Entity()
    gridstate.add((0, 0), entity)
    gridstate.add((1, 0), entity)

    with pytest.raises(ValueError, match="Duplicate EntityID"):
        to_world(gridstate)


def test_to_world_allocates_nested_inventory_entities() -> None:
    gridstate = GridState(1, 1, movement="cardinal", objectives=("exit",))
    item = Entity(collectible=Collectible())
    holder = Entity(inventory=Inventory(set()), inventory_list=[item])
    gridstate.add((0, 0), holder)

    world = to_world(gridstate)

    assert holder.entity_id == 1
    assert item.entity_id == 2
    assert world.get(holder.entity_id, Inventory) == Inventory({2})
    assert world.get(item.entity_id, Collectible) == Collectible()


def test_world_roundtrip_preserves_nested_entities_and_references() -> None:
    gridstate = GridState(
        7,
        5,
        movement="cardinal",
        objectives=("collect", "exit"),
        seed=123,
        step_cost=7,
        turn_limit=20,
    )
    agent = create_agent(health=10)
    inventory_item = create_key("red")
    status_effect = Entity(phasing=Phasing(), time_limit=TimeLimit(3))
    agent.inventory_list.append(inventory_item)
    agent.status_list.append(status_effect)
    gridstate.add((1, 1), agent)
    gridstate.add((2, 1), create_coin(3))
    gridstate.add((3, 1), create_core(5, required=True))
    gridstate.add((4, 1), create_door("red"))
    first_portal = create_portal()
    second_portal = create_portal(pair=first_portal)
    gridstate.add((0, 0), first_portal)
    gridstate.add((6, 4), second_portal)
    monster = create_monster(damage=2, path_chase_target=agent)
    gridstate.add((6, 1), monster)
    gridstate.add((0, 2), create_wall())
    gridstate.score = 11
    gridstate.turn = 4

    world = to_world(gridstate)
    roundtripped = from_world(world)

    assert roundtripped.width == gridstate.width
    assert roundtripped.height == gridstate.height
    assert roundtripped.movement == gridstate.movement
    assert roundtripped.objectives == gridstate.objectives
    assert roundtripped.seed == gridstate.seed
    assert roundtripped.step_cost == gridstate.step_cost
    assert roundtripped.turn_limit == gridstate.turn_limit
    assert roundtripped.score == gridstate.score
    assert roundtripped.turn == gridstate.turn

    agents = [
        obj
        for x in range(roundtripped.width)
        for y in range(roundtripped.height)
        for obj in roundtripped.grid[x][y]
        if obj.agent is not None
    ]
    monsters = [
        obj
        for x in range(roundtripped.width)
        for y in range(roundtripped.height)
        for obj in roundtripped.grid[x][y]
        if obj.path_chase is not None
    ]
    portals = [
        obj
        for x in range(roundtripped.width)
        for y in range(roundtripped.height)
        for obj in roundtripped.grid[x][y]
        if obj.portal is not None
    ]

    assert len(agents) == 1
    assert len(agents[0].inventory_list) == 1
    assert len(agents[0].status_list) == 1
    assert agents[0].inventory_list[0].key is not None
    assert agents[0].status_list[0].phasing is not None
    assert len(monsters) == 1
    assert monsters[0].path_chase_target_ref is agents[0]
    assert len(portals) == 2
    assert portals[0].portal_pair_ref is portals[1]
    assert portals[1].portal_pair_ref is portals[0]

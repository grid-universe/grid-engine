from grid_universe.env import Action
from grid_universe.gridstate.entity import Entity
from grid_universe.gridstate.factories import (
    create_agent,
    create_door,
    create_key,
)
from grid_universe.plugins.inventory.components import InventoryItem
from grid_universe.plugins.pickup.components import Collectible
from grid_universe.plugins.blocking.components import Blocking
from grid_universe.plugins.doorkey.components import Locked

from tests.integration.helpers import (
    entity_id,
    grid,
    inventory_of,
    step_agent,
    terminal_state,
    world_from,
)


def test_matching_key_unlocks_adjacent_door_and_is_consumed() -> None:
    gridstate = grid(3, 1)
    agent = create_agent()
    key = create_key("red")
    door = create_door("red")
    gridstate.add((0, 0), agent)
    gridstate.add((0, 0), key)
    gridstate.add((1, 0), door)

    world = world_from(gridstate)
    world = step_agent(world, agent, Action.PICK_UP)
    world = step_agent(world, agent, Action.USE_KEY)

    assert world.get(entity_id(door), Locked) is None
    assert world.get(entity_id(door), Blocking) is None
    assert entity_id(key) not in inventory_of(world, agent)


def test_door_stays_locked_without_matching_key() -> None:
    gridstate = grid(3, 1)
    agent = create_agent()
    wrong_key = create_key("blue")
    door = create_door("red")
    gridstate.add((0, 0), agent)
    gridstate.add((0, 0), wrong_key)
    gridstate.add((1, 0), door)

    world = world_from(gridstate)
    world = step_agent(world, agent, Action.PICK_UP)
    world = step_agent(world, agent, Action.USE_KEY)

    assert world.get(entity_id(door), Locked) is not None
    assert world.get(entity_id(door), Blocking) is not None
    assert entity_id(wrong_key) in inventory_of(world, agent)


def test_unlock_action_uses_one_key_per_door() -> None:
    gridstate = grid(3, 3)
    agent = create_agent()
    key = create_key("red")
    first_door = create_door("red")
    second_door = create_door("red")
    gridstate.add((1, 1), agent)
    gridstate.add((1, 1), key)
    gridstate.add((0, 1), first_door)
    gridstate.add((2, 1), second_door)

    world = world_from(gridstate)
    world = step_agent(world, agent, Action.PICK_UP)
    world = step_agent(world, agent, Action.USE_KEY)

    unlocked = [
        world.get(entity_id(first_door), Locked) is None,
        world.get(entity_id(second_door), Locked) is None,
    ]
    assert unlocked.count(True) == 1


def test_unlock_objective_wins_when_any_door_is_unlocked() -> None:
    gridstate = grid(3, 1, objectives=("unlock",))
    agent = create_agent()
    key = create_key("red")
    door = create_door("red")
    gridstate.add((0, 0), agent)
    gridstate.add((0, 0), key)
    gridstate.add((1, 0), door)

    world = world_from(gridstate)
    world = step_agent(world, agent, Action.PICK_UP)
    world = step_agent(world, agent, Action.USE_KEY)

    assert terminal_state(world).win


def test_unlock_does_nothing_without_inventory_or_with_nonkey_item() -> None:
    gridstate = grid(3, 1)
    agent = create_agent()
    agent.inventory = None
    door = create_door("red")
    gridstate.add((0, 0), agent)
    gridstate.add((1, 0), door)

    world = step_agent(world_from(gridstate), agent, Action.USE_KEY)

    assert world.get(entity_id(door), Locked) is not None

    gridstate = grid(3, 1)
    agent = create_agent()
    item = Entity(collectible=Collectible(), inventory_item=InventoryItem())
    door = create_door("red")
    gridstate.add((0, 0), agent)
    gridstate.add((0, 0), item)
    gridstate.add((1, 0), door)

    world = world_from(gridstate)
    world = step_agent(world, agent, Action.PICK_UP)
    world = step_agent(world, agent, Action.USE_KEY)

    assert world.get(entity_id(door), Locked) is not None
    assert entity_id(item) in inventory_of(world, agent)


def test_unlocks_multiple_adjacent_doors_when_enough_keys_are_available() -> None:
    gridstate = grid(3, 3)
    agent = create_agent()
    first_key = create_key("red")
    second_key = create_key("red")
    first_door = create_door("red")
    second_door = create_door("red")
    gridstate.add((1, 1), agent)
    gridstate.add((1, 1), first_key)
    gridstate.add((1, 1), second_key)
    gridstate.add((0, 1), first_door)
    gridstate.add((2, 1), second_door)

    world = world_from(gridstate)
    world = step_agent(world, agent, Action.PICK_UP)
    world = step_agent(world, agent, Action.USE_KEY)

    assert world.get(entity_id(first_door), Locked) is None
    assert world.get(entity_id(second_door), Locked) is None
    assert entity_id(first_key) not in inventory_of(world, agent)
    assert entity_id(second_key) not in inventory_of(world, agent)


def test_unlock_only_uses_actor_inventory() -> None:
    gridstate = grid(5, 3)
    first_agent = create_agent()
    second_agent = create_agent()
    first_key = create_key("red")
    second_key = create_key("blue")
    first_agent.inventory_list.append(first_key)
    second_agent.inventory_list.append(second_key)
    first_door = create_door("red")
    second_door = create_door("blue")
    gridstate.add((1, 1), first_agent)
    gridstate.add((3, 1), second_agent)
    gridstate.add((0, 1), first_door)
    gridstate.add((4, 1), second_door)

    world = step_agent(world_from(gridstate), first_agent, Action.USE_KEY)

    assert world.get(entity_id(first_door), Locked) is None
    assert world.get(entity_id(second_door), Locked) is not None
    assert entity_id(second_key) in inventory_of(world, second_agent)

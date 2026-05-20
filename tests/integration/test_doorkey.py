from grid_universe.env import Action
from grid_universe.plugins.agent.components import Agent
from grid_universe.plugins.inventory.components import InventoryItem
from grid_universe.plugins.pickup.components import Collectible
from grid_universe.plugins.blocking.components import Blocking
from grid_universe.plugins.doorkey.components import Locked

from tests.integration.helpers import (
    grid,
    inventory_of,
    step_agent,
    terminal_state,
    world_from,
)


def test_matching_key_unlocks_adjacent_door_and_is_consumed() -> None:
    builder = grid(3, 1)
    agent = builder.add_agent((0, 0)).last_entity_id
    key = builder.add_key((0, 0), "red").last_entity_id
    door = builder.add_door((1, 0), "red").last_entity_id

    world = world_from(builder)
    world = step_agent(world, agent, Action.PICK_UP)
    world = step_agent(world, agent, Action.USE_KEY)

    assert world.get(door, Locked) is None
    assert world.get(door, Blocking) is None
    assert key not in inventory_of(world, agent)


def test_door_stays_locked_without_matching_key() -> None:
    builder = grid(3, 1)
    agent = builder.add_agent((0, 0)).last_entity_id
    wrong_key = builder.add_key((0, 0), "blue").last_entity_id
    door = builder.add_door((1, 0), "red").last_entity_id

    world = world_from(builder)
    world = step_agent(world, agent, Action.PICK_UP)
    world = step_agent(world, agent, Action.USE_KEY)

    assert world.get(door, Locked) is not None
    assert world.get(door, Blocking) is not None
    assert wrong_key in inventory_of(world, agent)


def test_unlock_action_uses_one_key_per_door() -> None:
    builder = grid(3, 3)
    agent = builder.add_agent((1, 1)).last_entity_id
    builder.add_key((1, 1), "red")
    first_door = builder.add_door((0, 1), "red").last_entity_id
    second_door = builder.add_door((2, 1), "red").last_entity_id

    world = world_from(builder)
    world = step_agent(world, agent, Action.PICK_UP)
    world = step_agent(world, agent, Action.USE_KEY)

    unlocked = [
        world.get(first_door, Locked) is None,
        world.get(second_door, Locked) is None,
    ]
    assert unlocked.count(True) == 1


def test_unlock_objective_wins_when_any_door_is_unlocked() -> None:
    builder = grid(3, 1, objectives=("unlock",))
    agent = builder.add_agent((0, 0)).last_entity_id
    builder.add_key((0, 0), "red")
    builder.add_door((1, 0), "red")

    world = world_from(builder)
    world = step_agent(world, agent, Action.PICK_UP)
    world = step_agent(world, agent, Action.USE_KEY)

    assert terminal_state(world).win


def test_unlock_does_nothing_without_inventory_or_with_nonkey_item() -> None:
    builder = grid(3, 1)
    agent = builder.add((0, 0), Agent()).last_entity_id
    door = builder.add_door((1, 0), "red").last_entity_id

    world = step_agent(world_from(builder), agent, Action.USE_KEY)

    assert world.get(door, Locked) is not None

    builder = grid(3, 1)
    agent = builder.add_agent((0, 0)).last_entity_id
    item = builder.add((0, 0), Collectible(), InventoryItem()).last_entity_id
    door = builder.add_door((1, 0), "red").last_entity_id

    world = world_from(builder)
    world = step_agent(world, agent, Action.PICK_UP)
    world = step_agent(world, agent, Action.USE_KEY)

    assert world.get(door, Locked) is not None
    assert item in inventory_of(world, agent)


def test_unlocks_multiple_adjacent_doors_when_enough_keys_are_available() -> None:
    builder = grid(3, 3)
    agent = builder.add_agent((1, 1)).last_entity_id
    first_key = builder.add_key((1, 1), "red").last_entity_id
    second_key = builder.add_key((1, 1), "red").last_entity_id
    first_door = builder.add_door((0, 1), "red").last_entity_id
    second_door = builder.add_door((2, 1), "red").last_entity_id

    world = world_from(builder)
    world = step_agent(world, agent, Action.PICK_UP)
    world = step_agent(world, agent, Action.USE_KEY)

    assert world.get(first_door, Locked) is None
    assert world.get(second_door, Locked) is None
    assert first_key not in inventory_of(world, agent)
    assert second_key not in inventory_of(world, agent)


def test_unlock_only_uses_actor_inventory() -> None:
    builder = grid(5, 3)
    first_key = builder.add_key(None, "red").last_entity_id
    second_key = builder.add_key(None, "blue").last_entity_id
    first_agent = builder.add_agent((1, 1), inventory=[first_key]).last_entity_id
    second_agent = builder.add_agent((3, 1), inventory=[second_key]).last_entity_id
    first_door = builder.add_door((0, 1), "red").last_entity_id
    second_door = builder.add_door((4, 1), "blue").last_entity_id

    world = step_agent(world_from(builder), first_agent, Action.USE_KEY)

    assert world.get(first_door, Locked) is None
    assert world.get(second_door, Locked) is not None
    assert second_key in inventory_of(world, second_agent)

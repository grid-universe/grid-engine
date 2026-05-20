from grid_universe.env import Action
from grid_universe.core.world import World
from grid_universe.builder import (
    MovementName,
    ObjectiveNames,
)
from grid_universe.plugins.movement import resources as movement_resources
from grid_universe.plugins.blocking.components import Blocking
from grid_universe.plugins.clock.resources import Clock
from grid_universe.plugins.doorkey.components import Locked
from grid_universe.plugins.inventory.components import Inventory
from grid_universe.plugins.movement.resources import ActiveMovementRule
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.score.resources import Score
from grid_universe.plugins.terminal.resources import TerminalState
from tests.integration.helpers import RuntimeWorldBuilder, grid, step_world, world_from


def _world_with_agent(
    *,
    movement: MovementName = "cardinal",
    width: int = 5,
    height: int = 3,
    objectives: ObjectiveNames = ("exit",),
) -> tuple[RuntimeWorldBuilder, int]:
    builder = grid(
        width,
        height,
        movement=movement,
        objectives=objectives,
    )
    agent = builder.add_agent((1, 1)).last_entity_id
    return builder, agent


def _build_with_agent_id(
    builder: RuntimeWorldBuilder,
    agent: int,
) -> tuple[World, int]:
    world = world_from(builder)
    return world, agent


def test_movement_rules_are_plugins_not_a_registry() -> None:
    assert not hasattr(movement_resources, "MovementRegistry")


def test_cardinal_movement_plugin_moves_agent_one_tile() -> None:
    builder, agent = _world_with_agent()
    world, agent_id = _build_with_agent_id(builder, agent)
    world = step_world(world, Action.RIGHT, agent_id=agent_id)

    assert world.get(agent_id, Position) == Position(2, 1)


def test_wraparound_movement_plugin_wraps_at_grid_edge() -> None:
    builder, agent = _world_with_agent(movement="wraparound")
    world, agent_id = _build_with_agent_id(builder, agent)
    world = step_world(world, Action.LEFT, agent_id=agent_id)

    assert world.get(agent_id, Position) == Position(0, 1)

    world = step_world(world, Action.LEFT, agent_id=agent_id)

    assert world.get(agent_id, Position) == Position(4, 1)


def test_collect_and_exit_objective_uses_pickup_and_objective_plugins() -> None:
    builder, agent = _world_with_agent(objectives=("collect", "exit"))
    builder.add_core((2, 1), required=True)
    builder.add_exit((3, 1))

    world, agent_id = _build_with_agent_id(builder, agent)
    world = step_world(world, Action.RIGHT, agent_id=agent_id)
    world = step_world(world, Action.PICK_UP, agent_id=agent_id)
    world = step_world(world, Action.RIGHT, agent_id=agent_id)

    assert world.resources.get(TerminalState).win


def test_speed_boost_powerup_extends_movement_budget() -> None:
    builder, agent = _world_with_agent(width=6)
    builder.add_speed_boost((1, 1), move_budget=2)

    world, agent_id = _build_with_agent_id(builder, agent)
    world = step_world(world, Action.PICK_UP, agent_id=agent_id)
    world = step_world(world, Action.RIGHT, agent_id=agent_id)

    assert world.get(agent_id, Position) == Position(3, 1)


def test_doorkey_plugin_unlocks_matching_door() -> None:
    builder, agent = _world_with_agent()
    key = builder.add_key((1, 1), "red").last_entity_id
    door = builder.add_door((2, 1), "red").last_entity_id

    world, agent_id = _build_with_agent_id(builder, agent)
    world = step_world(world, Action.PICK_UP, agent_id=agent_id)
    world = step_world(world, Action.USE_KEY, agent_id=agent_id)

    assert world.get(door, Locked) is None
    assert world.get(door, Blocking) is None
    assert key not in world.get(agent_id, Inventory).item_ids


def test_push_plugin_moves_agent_and_box_together() -> None:
    builder, agent = _world_with_agent(width=5)
    box = builder.add_box((2, 1)).last_entity_id

    world, agent_id = _build_with_agent_id(builder, agent)
    world = step_world(world, Action.RIGHT, agent_id=agent_id)

    assert world.get(agent_id, Position) == Position(2, 1)
    assert world.get(box, Position) == Position(3, 1)


def test_ai_plugin_moves_autonomous_entities() -> None:
    builder, agent = _world_with_agent(width=5)
    box = builder.add_box(
        (2, 1), pushable=False, patrol_direction="right"
    ).last_entity_id

    world, agent_id = _build_with_agent_id(builder, agent)
    world = step_world(world, Action.WAIT, agent_id=agent_id)

    assert world.get(box, Position) == Position(3, 1)


def test_ai_plugin_pathfinds_toward_target() -> None:
    builder, agent = _world_with_agent(width=5)
    chaser = builder.add_monster((3, 1), damage=0, greedy_chase=agent).last_entity_id

    world, agent_id = _build_with_agent_id(builder, agent)
    world = step_world(world, Action.WAIT, agent_id=agent_id)

    assert world.get(chaser, Position) == Position(2, 1)


def test_world_builder_preserves_world_runtime_resources() -> None:
    builder, _ = _world_with_agent(movement="mirror", objectives=("collect", "exit"))
    world, _agent = _build_with_agent_id(builder, 1)
    world.resources.get(Score).value = 7

    assert world.resources.get(ActiveMovementRule).name == "mirror"
    assert world.resources.get(Score).value == 7
    assert world.resources.get(Clock).turn == 0

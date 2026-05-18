from grid_universe.env import Action
from grid_universe.core.world import World
from grid_universe.gridstate.convert import from_world, to_world
from grid_universe.gridstate.factories import (
    create_agent,
    create_box,
    create_core,
    create_door,
    create_exit,
    create_key,
    create_speed_boost_effect,
)
from grid_universe.gridstate.entity import BaseEntity
from grid_universe.gridstate.gridstate import GridState, ObjectiveNames
from grid_universe.plugins.movement import resources as movement_resources
from grid_universe.plugins.blocking.components import Blocking
from grid_universe.plugins.doorkey.components import Locked
from grid_universe.plugins.inventory.components import Inventory
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.terminal.resources import TerminalState
from grid_universe.presets.default import default_app_for_world
from tests.integration.helpers import step_world


def _world_with_agent(
    *,
    movement: str = "cardinal",
    width: int = 5,
    height: int = 3,
    objectives: ObjectiveNames = ("exit",),
) -> tuple[GridState, BaseEntity]:
    gridstate = GridState(
        width,
        height,
        movement=movement,
        objectives=objectives,
    )
    agent = create_agent()
    gridstate.add((1, 1), agent)
    return gridstate, agent


def _entity_id(entity: BaseEntity) -> int:
    assert entity.entity_id is not None
    return entity.entity_id


def _to_world_with_agent_id(
    gridstate: GridState,
    agent: BaseEntity,
) -> tuple[World, int]:
    world = to_world(gridstate)
    default_app_for_world(world).reset(world)
    return world, _entity_id(agent)


def test_movement_rules_are_plugins_not_a_registry() -> None:
    assert not hasattr(movement_resources, "MovementRegistry")


def test_cardinal_movement_plugin_moves_agent_one_tile() -> None:
    gridstate, agent = _world_with_agent()
    world, agent_id = _to_world_with_agent_id(gridstate, agent)
    world = step_world(world, Action.RIGHT, agent_id=agent_id)

    assert world.get(agent_id, Position) == Position(2, 1)


def test_wraparound_movement_plugin_wraps_at_grid_edge() -> None:
    gridstate, agent = _world_with_agent(movement="wraparound")
    world, agent_id = _to_world_with_agent_id(gridstate, agent)
    world = step_world(world, Action.LEFT, agent_id=agent_id)

    assert world.get(agent_id, Position) == Position(0, 1)

    world = step_world(world, Action.LEFT, agent_id=agent_id)

    assert world.get(agent_id, Position) == Position(4, 1)


def test_collect_and_exit_objective_uses_pickup_and_objective_plugins() -> None:
    gridstate, agent = _world_with_agent(objectives=("collect", "exit"))
    gridstate.add((2, 1), create_core(required=True))
    gridstate.add((3, 1), create_exit())

    world, agent_id = _to_world_with_agent_id(gridstate, agent)
    world = step_world(world, Action.RIGHT, agent_id=agent_id)
    world = step_world(world, Action.PICK_UP, agent_id=agent_id)
    world = step_world(world, Action.RIGHT, agent_id=agent_id)

    assert world.resources.get(TerminalState).win


def test_speed_boost_powerup_extends_movement_budget() -> None:
    gridstate, agent = _world_with_agent(width=6)
    gridstate.add((1, 1), create_speed_boost_effect(move_budget=2))

    world, agent_id = _to_world_with_agent_id(gridstate, agent)
    world = step_world(world, Action.PICK_UP, agent_id=agent_id)
    world = step_world(world, Action.RIGHT, agent_id=agent_id)

    assert world.get(agent_id, Position) == Position(3, 1)


def test_doorkey_plugin_unlocks_matching_door() -> None:
    gridstate, agent = _world_with_agent()
    key = create_key("red")
    door = create_door("red")
    gridstate.add((1, 1), key)
    gridstate.add((2, 1), door)

    world, agent_id = _to_world_with_agent_id(gridstate, agent)
    world = step_world(world, Action.PICK_UP, agent_id=agent_id)
    world = step_world(world, Action.USE_KEY, agent_id=agent_id)

    assert world.get(_entity_id(door), Locked) is None
    assert world.get(_entity_id(door), Blocking) is None
    assert _entity_id(key) not in world.get(agent_id, Inventory).item_ids


def test_push_plugin_moves_agent_and_box_together() -> None:
    gridstate, agent = _world_with_agent(width=5)
    box = create_box()
    gridstate.add((2, 1), box)

    world, agent_id = _to_world_with_agent_id(gridstate, agent)
    world = step_world(world, Action.RIGHT, agent_id=agent_id)

    assert world.get(agent_id, Position) == Position(2, 1)
    assert world.get(_entity_id(box), Position) == Position(3, 1)


def test_ai_plugin_moves_autonomous_entities() -> None:
    gridstate, agent = _world_with_agent(width=5)
    box = create_box(pushable=False, patrol_direction="right")
    gridstate.add((2, 1), box)

    world, agent_id = _to_world_with_agent_id(gridstate, agent)
    world = step_world(world, Action.WAIT, agent_id=agent_id)

    assert world.get(_entity_id(box), Position) == Position(3, 1)


def test_ai_plugin_pathfinds_toward_target() -> None:
    gridstate, agent = _world_with_agent(width=5)
    chaser = create_box(pushable=False)
    chaser.greedy_chase_target_ref = gridstate.objects_at((1, 1))[0]
    gridstate.add((3, 1), chaser)

    world, agent_id = _to_world_with_agent_id(gridstate, agent)
    world = step_world(world, Action.WAIT, agent_id=agent_id)

    assert world.get(_entity_id(chaser), Position) == Position(2, 1)


def test_gridstate_roundtrip_preserves_core_runtime_resources() -> None:
    gridstate, _ = _world_with_agent(movement="mirror", objectives=("collect", "exit"))
    gridstate.score = 7

    roundtripped = from_world(to_world(gridstate))

    assert roundtripped.movement == "mirror"
    assert roundtripped.objectives == ("collect", "exit")
    assert roundtripped.score == 7

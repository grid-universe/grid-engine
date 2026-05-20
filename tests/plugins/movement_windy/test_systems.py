from grid_universe.plugins.movement.actions import MoveAction
from grid_universe.plugins.agent.resources import AgentAction
from grid_universe.plugins.movement.messages import MoveBlocked, MoveSucceeded
from grid_universe.plugins.movement.intents import MoveIntent
from grid_universe.plugins.movement.resources import MoveBudget
from grid_universe.plugins.movement_windy import systems
from grid_universe.plugins.movement_windy.resources import WindyMove, WindyMoveState
from grid_universe.plugins.movement_windy.systems import (
    continue_windy_moves_system,
    start_windy_moves_system,
)
from grid_universe.plugins.position.components import Position
from tests.plugins.helpers import add_entity, make_world


class FixedWindRng:
    def __init__(self, seed: int) -> None:
        del seed

    def random(self) -> float:
        return 0.1

    def choice(self, values: list[tuple[int, int]]) -> tuple[int, int]:
        del values
        return (1, 0)


class NoWindRng:
    def __init__(self, seed: int) -> None:
        del seed

    def random(self) -> float:
        return 0.5


class OutOfBoundsWindRng:
    def __init__(self, seed: int) -> None:
        del seed

    def random(self) -> float:
        return 0.1

    def choice(self, values: list[tuple[int, int]]) -> tuple[int, int]:
        del values
        return (1, 0)


def test_windy_planner_emits_base_move_and_tracks_wind_state(monkeypatch) -> None:
    monkeypatch.setattr(systems.random, "Random", NoWindRng)
    world = make_world(width=4, height=1, movement="windy")
    agent_id = add_entity(world, Position(0, 0))
    world.resources.add(AgentAction(MoveAction("right"), agent_id))

    start_windy_moves_system(world)

    assert world.intents.get(MoveIntent) == [
        MoveIntent(agent_id, Position(1, 0), require_agent=True)
    ]
    assert world.resources.get(WindyMoveState).pending == {
        agent_id: WindyMove(
            MoveAction("right"), remaining_action_steps=1, wind_pending=True
        )
    }


def test_windy_continuation_can_emit_extra_random_wind_step(monkeypatch) -> None:
    monkeypatch.setattr(systems.random, "Random", FixedWindRng)
    world = make_world(width=4, height=1, movement="windy")
    agent_id = add_entity(world, Position(1, 0))
    world.resources.get(WindyMoveState).pending[agent_id] = WindyMove(
        MoveAction("right"),
        remaining_action_steps=1,
        wind_pending=True,
    )
    world.messages.emit(MoveSucceeded(agent_id, Position(0, 0), Position(1, 0)))

    continue_windy_moves_system(world)

    assert world.intents.get(MoveIntent) == [
        MoveIntent(agent_id, Position(2, 0), require_agent=True)
    ]
    assert world.resources.get(WindyMoveState).pending == {
        agent_id: WindyMove(
            MoveAction("right"), remaining_action_steps=1, wind_pending=False
        )
    }


def test_windy_continuation_finishes_when_no_wind_applies(monkeypatch) -> None:
    monkeypatch.setattr(systems.random, "Random", NoWindRng)
    world = make_world(width=4, height=1, movement="windy")
    agent_id = add_entity(world, Position(1, 0))
    world.resources.get(WindyMoveState).pending[agent_id] = WindyMove(
        MoveAction("right"),
        remaining_action_steps=1,
        wind_pending=True,
    )
    world.messages.emit(MoveSucceeded(agent_id, Position(0, 0), Position(1, 0)))

    continue_windy_moves_system(world)

    assert world.intents.get(MoveIntent) == []
    assert world.resources.get(WindyMoveState).pending == {}


def test_windy_planner_emits_no_move_when_base_move_leaves_grid() -> None:
    world = make_world(width=2, height=1, movement="windy")
    agent_id = add_entity(world, Position(0, 0))
    world.resources.add(AgentAction(MoveAction("left"), agent_id))

    start_windy_moves_system(world)

    assert world.intents.get(MoveIntent) == []
    assert world.resources.get(WindyMoveState).pending == {}


def test_windy_planner_ignores_missing_position_or_empty_budget() -> None:
    world = make_world(width=2, height=1, movement="windy")
    agent_id = add_entity(world, None)
    world.resources.add(AgentAction(MoveAction("right"), agent_id))

    start_windy_moves_system(world)

    assert world.intents.get(MoveIntent) == []

    world = make_world(width=2, height=1, movement="windy")
    agent_id = add_entity(world, Position(0, 0))
    world.resources.add(AgentAction(MoveAction("right"), agent_id))
    world.resources.get(MoveBudget).count = 0

    start_windy_moves_system(world)

    assert world.intents.get(MoveIntent) == []


def test_windy_continuation_handles_block_and_action_budget(monkeypatch) -> None:
    monkeypatch.setattr(systems.random, "Random", NoWindRng)
    world = make_world(width=4, height=1, movement="windy")
    agent_id = add_entity(world, Position(1, 0))
    world.resources.get(WindyMoveState).pending[agent_id] = WindyMove(
        MoveAction("right"),
        remaining_action_steps=2,
        wind_pending=True,
    )
    world.messages.emit(MoveSucceeded(agent_id, Position(0, 0), Position(1, 0)))

    continue_windy_moves_system(world)

    assert world.intents.get(MoveIntent) == [
        MoveIntent(agent_id, Position(2, 0), require_agent=True)
    ]

    world.messages.clear()
    world.messages.emit(MoveBlocked(agent_id, Position(1, 0), Position(2, 0)))
    continue_windy_moves_system(world)

    assert world.resources.get(WindyMoveState).pending == {}


def test_windy_continuation_skips_out_of_bounds_wind(monkeypatch) -> None:
    monkeypatch.setattr(systems.random, "Random", OutOfBoundsWindRng)
    world = make_world(width=2, height=1, movement="windy")
    agent_id = add_entity(world, Position(1, 0))
    world.resources.get(WindyMoveState).pending[agent_id] = WindyMove(
        MoveAction("right"),
        remaining_action_steps=1,
        wind_pending=True,
    )
    world.messages.emit(MoveSucceeded(agent_id, Position(0, 0), Position(1, 0)))

    continue_windy_moves_system(world)

    assert world.intents.get(MoveIntent) == []
    assert world.resources.get(WindyMoveState).pending == {}

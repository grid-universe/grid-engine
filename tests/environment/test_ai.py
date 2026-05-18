from grid_universe.env import Action
from grid_universe.core.world import World
from grid_universe.env import GridUniverseEnv
from grid_universe.gridstate.convert import to_world
from grid_universe.gridstate.factories import (
    create_agent,
    create_exit,
    create_monster,
    create_wall,
)
from grid_universe.gridstate.gridstate import GridState
from grid_universe.plugins.observation_grid.resources import GridObservation
from grid_universe.plugins.ai_greedy_chase.components import GreedyChase
from grid_universe.plugins.ai_path_chase.components import PathChase
from grid_universe.plugins.ai_patrol.components import Patrol
from grid_universe.plugins.position.components import Position

from tests.environment.helpers import env_world


def _ai_level(seed: int = 3) -> World:
    gridstate = GridState(
        7,
        5,
        movement="cardinal",
        objectives=("exit",),
        seed=seed,
        turn_limit=10,
        step_cost=0,
    )
    agent = create_agent(health=20)
    gridstate.add((4, 2), agent)
    gridstate.add((1, 2), create_monster(damage=1, greedy_chase_target=agent))
    gridstate.add((0, 2), create_monster(damage=1, path_chase_target=agent))
    gridstate.add(
        (2, 0),
        create_monster(damage=1, patrol_direction="right", patrol_speed=2),
    )
    gridstate.add((1, 2), create_wall())
    gridstate.add((6, 4), create_exit())
    return to_world(gridstate)


def test_grid_env_ai_plugins_move_on_wait() -> None:
    env = GridUniverseEnv(initial_state_fn=_ai_level, observation_type="grid")
    env.reset()

    obs, reward, terminated, truncated, _ = env.step(Action.WAIT)

    assert isinstance(obs, GridObservation)
    assert reward == 0.0
    assert not terminated
    assert not truncated

    world = env_world(env)
    greedy_id = next(iter(world.components(GreedyChase)))
    path_id = next(iter(world.components(PathChase)))
    patrol_id = next(iter(world.components(Patrol)))
    assert world.get(greedy_id, Position) == Position(2, 2)
    assert world.get(path_id, Position) == Position(0, 3)
    assert world.get(patrol_id, Position) == Position(4, 0)

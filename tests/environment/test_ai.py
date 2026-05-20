from grid_universe.env import Action
from grid_universe.core.world import World
from grid_universe.env import GridUniverseEnv
from grid_universe.builder import WorldBuilder
from grid_universe.plugins.observation_grid.resources import GridObservation
from grid_universe.plugins.ai_greedy_chase.components import GreedyChase
from grid_universe.plugins.ai_path_chase.components import PathChase
from grid_universe.plugins.ai_patrol.components import Patrol
from grid_universe.plugins.position.components import Position

from tests.environment.helpers import env_world


def _ai_world(seed: int = 3) -> World:
    builder = WorldBuilder(7, 5).with_seed(seed).with_turn_limit(10)
    agent = builder.add_agent((4, 2), health=20).last_entity_id
    builder.add_monster((1, 2), damage=1, greedy_chase=agent)
    builder.add_monster((0, 2), damage=1, path_chase=agent)
    builder.add_monster((2, 0), damage=1, patrol_direction="right", patrol_speed=2)
    builder.add_wall((1, 2))
    builder.add_exit((6, 4))
    return builder.build()


def test_grid_env_ai_plugins_move_on_wait() -> None:
    env = GridUniverseEnv(initial_state_fn=_ai_world, observation_type="grid")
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

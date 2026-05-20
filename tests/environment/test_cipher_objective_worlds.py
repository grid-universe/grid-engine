from grid_universe.env import GridUniverseEnv
from grid_universe.examples.cipher_objective_worlds import (
    generate,
    to_cipher_challenge,
)
from grid_universe.examples.maze import generate as generate_maze
from grid_universe.plugins.observation_grid.resources import GridObservation
from grid_universe.plugins.terminal.resources import TerminalState


def test_cipher_challenge_keeps_objectives_out_of_world_generation() -> None:
    base_world = generate_maze(
        width=5,
        height=5,
        num_required_items=1,
        num_reward_items=0,
        num_portals=0,
        num_doors=0,
        boxes=[],
        powerups=[],
        hazards=[],
        enemies=[],
        seed=1,
    )

    challenge = to_cipher_challenge(
        base_world,
        [("collect the core", ("collect", "exit"))],
        seed=1,
    )

    assert challenge.objectives == ("collect", "exit")
    assert challenge.world.resources.get(TerminalState).message == "collect the core"


def test_cipher_challenge_objectives_are_installed_by_app() -> None:
    challenge = generate(
        width=5,
        height=5,
        num_required_items=1,
        cipher_objective_pairs=[("collect the core", ("collect", "exit"))],
        seed=1,
    )
    env = GridUniverseEnv(
        initial_state_fn=lambda: challenge.world,
        observation_type="grid",
        objectives=challenge.objectives,
    )

    obs, _ = env.reset()

    assert isinstance(obs, GridObservation)
    assert obs.world["objectives"] == ("collect", "exit")

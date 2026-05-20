from __future__ import annotations
from collections.abc import Iterable
from dataclasses import dataclass
import random

from grid_universe.core.world import World
from grid_universe.env import GridUniverseEnv, ImageObservation
from grid_universe.builder import ObjectiveNames
from grid_universe.plugins.observation_grid.resources import GridObservation
from grid_universe.plugins.terminal.api import set_terminal_message
from grid_universe.examples import maze


TURN_LIMIT = 20
OBJECTIVE_NAMES: frozenset[str] = frozenset({"collect", "exit", "push", "unlock"})


CipherObjectivePair = tuple[str, ObjectiveNames]


@dataclass(frozen=True)
class CipherChallenge:
    world: World
    objectives: ObjectiveNames


def _sample_cipher_pair(
    rng: random.Random,
    pairs: Iterable[CipherObjectivePair],
) -> CipherObjectivePair:
    """Sample a valid (cipher, objective_names) pair.

    Args:
        rng: Random source.
        pairs: Iterable of (cipher, objective_names) pairs. Each objective name must
            be one of the built-in objective plugin names.

    Returns:
        CipherObjectivePair: A single sampled valid pair.

    Raises:
        ValueError: If no valid pairs are provided.
    """
    items: list[CipherObjectivePair] = [
        (c, objectives)
        for c, objectives in pairs
        if c
        and objectives
        and all(objective in OBJECTIVE_NAMES for objective in objectives)
    ]
    if not items:
        raise ValueError(
            "cipher_objective_pairs must contain at least one valid (cipher, objectives) pair"
        )
    return rng.choice(items)


def to_cipher_challenge(
    base_world: World,
    cipher_text_pairs: Iterable[CipherObjectivePair],
    seed: int | None = None,
) -> CipherChallenge:
    """Transform an existing state into a cipher micro-world variant.

    Args:
        base_world: Source world (e.g. from ``maze.generate``).
        cipher_text_pairs: Iterable of (cipher_text, objective_names) pairs (required).
            At least one valid pair (objective registered) must be present.
        seed: Optional seed for deterministic sampling of the pair.

    Returns:
        CipherChallenge: New world with terminal cipher text, plus the selected
            app objective names to install separately.

    Raises:
        ValueError: If no valid pairs are supplied.
    """
    rng = random.Random(seed)
    cipher, objectives = _sample_cipher_pair(rng, cipher_text_pairs)
    world = base_world.clone()
    set_terminal_message(world, cipher)
    return CipherChallenge(world=world, objectives=objectives)


def generate(
    width: int,
    height: int,
    num_required_items: int,
    cipher_objective_pairs: Iterable[CipherObjectivePair],
    seed: int | None = None,
) -> CipherChallenge:
    """Generate a cipher micro-world using the maze generator and adapt it.

    Args:
        width: Grid width.
        height: Grid height.
        num_required_items: Number of required cores in the base maze.
        cipher_objective_pairs: Iterable of (cipher, objective_names) pairs; required.
        seed: Deterministic seed for maze + cipher sampling.

    Returns:
        CipherChallenge: Cipher world state and the app objectives to install.
    """
    base = maze.generate(
        width=width,
        height=height,
        num_required_items=num_required_items,
        num_reward_items=0,
        num_portals=0,
        num_doors=0,
        health=5,
        movement_cost=3,
        required_item_reward=0,
        reward_item_reward=0,
        boxes=[],
        powerups=[],
        hazards=[],
        enemies=[],
        wall_percentage=0.8,
        seed=seed,
        turn_limit=TURN_LIMIT,
    )

    return to_cipher_challenge(base, cipher_objective_pairs, seed=seed)


def redact_objective(
    obs: ImageObservation | GridObservation,
) -> ImageObservation | GridObservation:
    if isinstance(obs, GridObservation):
        obs.world["objectives"] = "<REDACTED>"
    else:
        obs["info"]["world"]["objectives"] = "<REDACTED>"
    return obs


def patch_env_redact_objective(env: GridUniverseEnv) -> None:
    _orig_get_obs = env._get_obs
    env._get_obs = lambda: redact_objective(_orig_get_obs())  # type: ignore


__all__ = [
    "CipherChallenge",
    "generate",
    "to_cipher_challenge",
    "redact_objective",
    "patch_env_redact_objective",
]

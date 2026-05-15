"""Gymnasium environment wrapper for Grid Universe.

Provides a structured observation that pairs a rendered RGBA image with rich
info dictionaries (agent status / inventory / active effects, environment
config). Reward is the delta of ``state.score`` per step. ``terminated`` is
``True`` on win, ``truncated`` on lose.

ImageObservation schema (see docs for full details):

```python
{
    "image": np.ndarray(H,W,4),
    "info": {
            "agent": {...},
            "status": {...},
            "config": {...},
            "message": str  # empty string if None
    }
}
```

or

```python
GridState  # if observation_type="gridstate"
```

Usage:

```python
from grid_universe.env import GridUniverseEnv
from grid_universe.examples.maze import generate as maze_generate

env = GridUniverseEnv(initial_state_fn=maze_generate, width=9, height=9, seed=123)
```

Customization hooks:
    * ``initial_state_fn``: Provide a callable that returns a fully built ``World``.
    * ``render_image_map`` / resolution let you swap assets or resolution.

The environment is purposely *not* vectorized; wrap externally if needed.
"""

import string
import gymnasium as gym
from gymnasium import spaces

import numpy as np
from collections.abc import Callable
from typing import Any, TypedDict, cast
from numpy.typing import NDArray

from PIL.Image import Image as PILImage

from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.grid.convert import (
    from_world,
    objective_name,
)
from grid_universe.grid.gridstate import (
    GridState,
)
from grid_universe.actions import Action as Action
from grid_universe.plugins.agent.components import Agent
from grid_universe.plugins.appearance.components import Appearance
from grid_universe.plugins.clock.resources import Clock
from grid_universe.plugins.damage.components import Health
from grid_universe.plugins.doorkey.components import Key
from grid_universe.plugins.effect_immunity.components import Immunity
from grid_universe.plugins.effect_phasing.components import Phasing
from grid_universe.plugins.effect_speed_boost.components import SpeedBoost
from grid_universe.plugins.inventory.components import Inventory
from grid_universe.plugins.movement.resources import ActiveMovementRule
from grid_universe.plugins.objective_collect.components import Required
from grid_universe.plugins.pickup.components import Collectible
from grid_universe.plugins.position.resources import GridConfig
from grid_universe.plugins.score.components import Reward
from grid_universe.plugins.score.resources import Score
from grid_universe.plugins.status.components import Status, TimeLimit, UsageLimit
from grid_universe.plugins.terminal.resources import TerminalState
from grid_universe.renderer.image import (
    DEFAULT_ASSET_ROOT,
    DEFAULT_RESOLUTION,
    DEFAULT_IMAGE_MAP,
    ImageRenderer,
    ImageMap,
)
from grid_universe.step import step


class EffectEntry(TypedDict):
    """Single active effect entry.

    Fields use sentinel defaults in the runtime observation:
      * Empty string ("") for absent text fields.
      * -1 for numeric fields that are logically None / not applicable.
    """

    id: int  # Unique effect entity id
    type: str  # "" | "IMMUNITY" | "PHASING" | "SPEEDBOOST"
    limit_type: str  # "" | "TIME" | "USAGE"
    limit_amount: int  # -1 if no limit
    move_budget: int  # SpeedBoost move budget (or -1 if not SPEEDBOOST)


class InventoryItem(TypedDict):
    """Inventory item entry (key / core / coin / generic item)."""

    id: int
    type: str  # "key" | "core" | "coin" | "item"
    key_id: str  # "" if not a key
    appearance_name: str  # "" if not known / provided


class HealthInfo(TypedDict):
    """Health block; -1 indicates missing (agent has no health component)."""

    current: int
    max: int


class AgentInfo(TypedDict):
    """Agent sub‑observation grouping health, effects and inventory."""

    health: HealthInfo
    effects: list[EffectEntry]
    inventory: list[InventoryItem]


class StatusInfo(TypedDict):
    """Environment status (score, phase, current turn)."""

    score: int
    phase: str  # "win" | "lose" | "ongoing"
    turn: int


class ConfigInfo(TypedDict):
    """Environment configuration."""

    movement: str
    objective: str
    seed: int  # -1 if None
    width: int
    height: int
    turn_limit: int  # -1 if unlimited


class InfoDict(TypedDict):
    """Full structured info payload accompanying every observation."""

    agent: AgentInfo
    status: StatusInfo
    config: ConfigInfo
    message: str  # Narrative / status message ("" if none)


ImageArray = NDArray[np.uint8]


class ImageObservation(TypedDict):
    """Top‑level observation returned by the environment.

    image: RGBA image array (H x W x 4, dtype=uint8)
    info:  Rich structured dictionaries (see `InfoDict`).
    """

    image: ImageArray
    info: InfoDict


def _serialize_effect(world: World, effect_id: EntityID) -> dict[str, Any]:
    """Serialize an effect entity.

    Args:
        world (World): Current world snapshot.
        effect_id (EntityID): Entity id for the effect object.

    Returns:
        dict[str, Any]: JSON‑friendly payload with id, type, limit metadata and
            speed move budget if applicable.
    """
    # Start with sentinel defaults to guarantee presence of every field
    effect_type: str = ""
    limit_type: str = ""  # TIME | USAGE | ""
    limit_amount: int = -1
    move_budget: int = -1

    if world.has(effect_id, Immunity):
        effect_type = "IMMUNITY"
    elif world.has(effect_id, Phasing):
        effect_type = "PHASING"
    speed = world.get(effect_id, SpeedBoost)
    if speed is not None:
        effect_type = "SPEEDBOOST"
        move_budget = int(speed.move_budget)

    # Limits: usage takes precedence if both present
    time_limit = world.get(effect_id, TimeLimit)
    if time_limit is not None:
        limit_type = "TIME"
        limit_amount = int(time_limit.amount)
    usage_limit = world.get(effect_id, UsageLimit)
    if usage_limit is not None:
        limit_type = "USAGE"
        limit_amount = int(usage_limit.amount)

    return {
        "id": int(effect_id),
        "type": effect_type,
        "limit_type": limit_type,
        "limit_amount": limit_amount,
        "move_budget": move_budget,
    }


def _serialize_inventory_item(world: World, item_id: EntityID) -> dict[str, Any]:
    """Serialize an inventory item (key / collectible / generic).

    Returns type categorization plus optional appearance hint.
    """
    item: dict[str, Any] = {
        "id": int(item_id),
        "type": "item",  # default
        "key_id": "",  # sentinel empty string
        "appearance_name": "",  # sentinel empty string
    }
    key = world.get(item_id, Key)
    if key is not None:
        item["type"] = "key"
        item["key_id"] = str(key.key_id)

    appearance = world.get(item_id, Appearance)
    if key is None:
        if world.has(item_id, Required):
            item["type"] = "core"
        elif (
            world.has(item_id, Collectible)
            or world.has(item_id, Reward)
            or (appearance is not None and appearance.name == "coin")
        ):
            item["type"] = "coin"
    if appearance is not None:
        item["appearance_name"] = appearance.name
    return item


def agent_observation_dict(world: World, agent_id: EntityID) -> AgentInfo:
    """Compose structured agent sub‑observation.

    Includes health, list of active effect entries, and inventory items.
    Missing health is represented by ``None`` values which are later converted
    to sentinel numbers in the space definition (-1) when serialized to numpy
    arrays (Gym leaves them as ints here).
    """
    # Health
    hp = world.get(agent_id, Health)
    health_dict: dict[str, Any] = {
        "current": int(hp.current) if hp else -1,
        "max": int(hp.max) if hp else -1,
    }

    # Active effects (status)
    effects: list[dict[str, Any]] = []
    status = world.get(agent_id, Status)
    if status is not None:
        for eff_id in status.effect_ids:
            effects.append(_serialize_effect(world, eff_id))

    # Inventory items
    inv_items: list[dict[str, Any]] = []
    inv = world.get(agent_id, Inventory)
    if inv:
        for item_eid in inv.item_ids:
            inv_items.append(_serialize_inventory_item(world, item_eid))

    return cast(
        AgentInfo,
        {
            "health": health_dict,
            "effects": tuple(effects),
            "inventory": tuple(inv_items),
        },
    )


def env_status_observation_dict(world: World) -> StatusInfo:
    """Status portion of observation (score, phase, turn)."""
    # Derive phase for clarity
    terminal = world.resources.get(TerminalState)
    phase = "ongoing"
    if terminal.win:
        phase = "win"
    elif terminal.lose:
        phase = "lose"
    score = world.resources.get(Score)
    clock = world.resources.get(Clock)
    return cast(
        StatusInfo,
        {
            "score": int(score.value),
            "phase": phase,
            "turn": int(clock.turn),
        },
    )


def env_config_observation_dict(world: World) -> ConfigInfo:
    """Config portion of observation (function names, seed, dimensions)."""
    movement = world.resources.get(ActiveMovementRule)
    grid = world.resources.get(GridConfig)
    clock = world.resources.get(Clock)
    return cast(
        ConfigInfo,
        {
            "movement": movement.name,
            "objective": objective_name(world),
            "seed": grid.seed if grid.seed is not None else -1,
            "width": grid.width,
            "height": grid.height,
            "turn_limit": clock.turn_limit if clock.turn_limit is not None else -1,
        },
    )


class GridUniverseEnv(gym.Env[ImageObservation | GridState, np.integer]):
    """Gymnasium ``Env`` implementation for the Grid Universe."""

    metadata = {"render_modes": ["human", "rgb_array"]}

    def __init__(
        self,
        initial_state_fn: Callable[..., World],
        render_mode: str = "rgb_array",
        render_resolution: int = DEFAULT_RESOLUTION,
        render_image_map: ImageMap = DEFAULT_IMAGE_MAP,
        render_asset_root: str = DEFAULT_ASSET_ROOT,
        observation_type: str = "image",
        **kwargs: Any,
    ):
        """Create a new environment instance.

        Args:
            render_mode (str): "rgb_array" to return PIL image frames, "human" to open a window.
            render_resolution (int): Width (pixels) of rendered image (height derived).
            render_image_map (ImageMap): Mapping of ``(appearance_name, properties)`` to asset paths.
            initial_state_fn (Callable[..., World]): Callable returning an initial ``World``.
            **kwargs: Forwarded to ``initial_state_fn`` (e.g., size, densities, seed).
        """
        # Observation type: "image" (default behavior) or "gridstate" (returns GridState dataclass)
        if observation_type not in {"image", "gridstate"}:
            raise ValueError(
                f"Unsupported observation_type '{observation_type}'. Expected 'image' or 'gridstate'."
            )
        if render_mode not in self.metadata["render_modes"]:
            raise ValueError(
                f"Unsupported render_mode '{render_mode}'. Expected one of {self.metadata['render_modes']}."
            )

        self._observation_type = observation_type

        # Initial state factory and kwargs
        self._initial_state_fn = initial_state_fn
        self._initial_state_kwargs = kwargs

        # Runtime state
        self.state: World | None = None
        self.agent_id: EntityID | None = None

        # Basic config
        self.width: int = int(kwargs.get("width", 9))
        self.height: int = int(kwargs.get("height", 9))
        self._render_resolution = render_resolution
        self._render_image_map = render_image_map
        self._render_asset_root = render_asset_root
        self._render_mode = render_mode

        self._image_renderer: ImageRenderer | None = None
        self.observation_space = self._build_observation_space()

        # Actions
        self.action_space = spaces.Discrete(len(Action))

        # Initialize first episode
        self.reset()

    def _build_observation_space(self) -> spaces.Space[Any]:
        if self._observation_type == "gridstate":
            # GridState is an arbitrary Python object, so Gymnasium cannot
            # express its full shape as a standard space.
            return spaces.Discrete(1)

        render_width = self._render_resolution
        render_height = (self._render_resolution * self.height) // self.width

        base_chars = (
            string.ascii_lowercase + string.ascii_uppercase + string.digits + "_"
        )
        text_space_short = spaces.Text(
            max_length=32, min_length=0, charset=base_chars
        )  # enums
        text_space_medium = spaces.Text(
            max_length=128, min_length=0, charset=base_chars
        )  # fn names
        text_space_long = spaces.Text(
            max_length=512, min_length=0, charset=string.printable
        )

        def int_space(low: int, high: int) -> spaces.Discrete[np.int64]:
            return spaces.Discrete(high - low + 1, start=low, dtype=np.int64)

        # Effect entry: use "" for absent strings, -1 for absent numbers
        effect_space = spaces.Dict(
            {
                "id": int_space(0, 1_000_000_000),
                "type": text_space_short,  # "", "IMMUNITY", "PHASING", "SPEEDBOOST"
                "limit_type": text_space_short,  # "", "TIME", "USAGE"
                "limit_amount": int_space(-1, 1_000_000_000),  # -1 if none
                "move_budget": int_space(-1, 1_000_000),  # -1 if N/A
            }
        )

        # Inventory item: type in {"key","core","coin","item"}; empty strings for optional text
        item_space = spaces.Dict(
            {
                "id": int_space(0, 1_000_000_000),
                "type": text_space_short,
                "key_id": text_space_medium,  # "" if not a key
                "appearance_name": text_space_short,  # "" if unknown
            }
        )

        # Health: -1 to indicate missing
        health_space = spaces.Dict(
            {
                "current": int_space(-1, 1_000_000),
                "max": int_space(-1, 1_000_000),
            }
        )

        return cast(
            gym.Space[ImageObservation],
            spaces.Dict(
                {
                    "image": spaces.Box(
                        low=0,
                        high=255,
                        shape=(render_height, render_width, 4),
                        dtype=np.uint8,
                    ),
                    "info": spaces.Dict(
                        {
                            "agent": spaces.Dict(
                                {
                                    "health": health_space,
                                    "effects": spaces.Sequence(effect_space),
                                    "inventory": spaces.Sequence(item_space),
                                }
                            ),
                            "status": spaces.Dict(
                                {
                                    "score": int_space(-1_000_000_000, 1_000_000_000),
                                    "phase": text_space_short,
                                    "turn": int_space(0, 1_000_000_000),
                                }
                            ),
                            "config": spaces.Dict(
                                {
                                    "movement": text_space_medium,
                                    "objective": text_space_medium,
                                    "seed": int_space(-1_000_000_000, 1_000_000_000),
                                    "width": int_space(1, 10_000),
                                    "height": int_space(1, 10_000),
                                    "turn_limit": int_space(-1, 1_000_000_000),
                                }
                            ),
                            "message": text_space_long,
                        }
                    ),
                }
            ),
        )

    @property
    def gridstate(self) -> GridState:
        """Return the current state as a GridState dataclass"""
        assert self.state is not None, (
            "Environment state is not initialized. Call reset() to initialize."
        )
        return from_world(self.state)

    def reset(
        self, *, seed: int | None = None, options: dict[str, object] | None = None
    ) -> tuple[ImageObservation | GridState, dict[str, object]]:
        """Start a new episode.

        Args:
            seed (int | None): Override the procedural seed passed to the state factory.
            options (dict | None): Gymnasium options (unused).

        Returns:
            Tuple[ImageObservation, dict]: ImageObservation dict and empty info dict per Gymnasium API.
        """
        super().reset(seed=seed)
        state_kwargs = self._initial_state_kwargs
        if seed is not None:
            state_kwargs = {**state_kwargs, "seed": seed}
        self.state = self._initial_state_fn(**state_kwargs)
        grid = self.state.resources.get(GridConfig)
        self.width = grid.width
        self.height = grid.height
        self.observation_space = self._build_observation_space()
        try:
            self.agent_id = next(iter(self.state.components(Agent)))
        except StopIteration:
            raise ValueError("Generated initial state has no agent defined.")
        if self._observation_type == "image":
            self._setup_renderer()
        obs = self._get_obs()
        return obs, self._get_info()

    def step(
        self, action: np.integer | int | Action
    ) -> tuple[ImageObservation | GridState, float, bool, bool, dict[str, object]]:
        """Apply one environment step.

        Args:
            action (int | np.integer | Action): Integer index (or ``Action`` enum
                member) selecting an action from the discrete action space.

        Returns:
            Tuple[ImageObservation, float, bool, bool, dict]: ``(observation, reward, terminated, truncated, info)``.
        """
        assert self.state is not None and self.agent_id is not None

        step_action: Action = Action.WAIT  # default fallback

        if isinstance(action, Action):
            step_action = action
        else:
            # Try coercing to int (covers plain int and numpy integer). If this fails, raise.
            try:
                action_index = int(action)
            except Exception as exc:
                raise TypeError(
                    f"Action must be int-compatible or Action; got {type(action)!r}"
                ) from exc

            if not 0 <= action_index < len(Action):
                raise ValueError(
                    f"Invalid action index {action_index}; expected 0..{len(Action) - 1}"
                )

            step_action = list(Action)[action_index]

        prev_score = self.state.resources.get(Score).value
        self.state = step(self.state, step_action, agent_id=self.agent_id)
        terminal = self.state.resources.get(TerminalState)
        reward = float(self.state.resources.get(Score).value - prev_score)
        obs = self._get_obs()
        terminated = terminal.win
        truncated = terminal.lose
        info = self._get_info()
        return obs, reward, terminated, truncated, info

    def render(self, mode: str | None = None) -> PILImage | None:  # type: ignore
        """Render the current state.

        Args:
            mode (str | None): "human" to display, "rgb_array" to return PIL image. Defaults to
                the instance's configured render mode.
        """
        render_mode = mode or self._render_mode
        assert self.state is not None
        self._setup_renderer()
        assert self._image_renderer is not None
        img = self._image_renderer.render(self.state)
        if render_mode == "human":
            img.show()
            return None
        elif render_mode == "rgb_array":
            return img
        else:
            raise NotImplementedError(f"Render mode '{render_mode}' not supported.")

    def state_info(self) -> InfoDict:
        """Return structured ``info`` sub-dict used in observations."""
        assert self.state is not None and self.agent_id is not None
        info_dict: InfoDict = {
            "agent": agent_observation_dict(self.state, self.agent_id),
            "status": env_status_observation_dict(self.state),
            "config": env_config_observation_dict(self.state),
            "message": self.state.resources.get(TerminalState).message or "",
        }
        return info_dict

    def _get_obs(self) -> ImageObservation | GridState:
        """Internal helper constructing the observation per observation_type.

        observation_type="image": returns ImageObservation (dict with image + info)
        observation_type="gridstate": returns a ``GridState`` object produced
            via grid.convert.from_world(world). This allows algorithms to
            reason over symbolic grid/entity structures directly.
        """
        assert self.state is not None and self.agent_id is not None
        if self._observation_type == "gridstate":
            return self.gridstate

        # Default image observation path
        self._setup_renderer()
        assert self._image_renderer is not None
        img = self._image_renderer.render(self.state)
        img_np: ImageArray = np.array(img)
        info_dict: InfoDict = self.state_info()
        return cast(ImageObservation, {"image": img_np, "info": info_dict})

    def _get_info(self) -> dict[str, object]:
        """Return per-step metadata."""
        return {}

    def _setup_renderer(self) -> None:
        """(Re)initialize the image renderer if needed."""
        if self._image_renderer is None:
            self._image_renderer = ImageRenderer(
                resolution=self._render_resolution,
                image_map=self._render_image_map,
                asset_root=self._render_asset_root,
            )

    def close(self) -> None:
        """Release any renderer resources (no-op placeholder)."""
        pass

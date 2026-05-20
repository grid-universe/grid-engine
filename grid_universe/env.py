"""Gymnasium environment wrapper for Grid Universe.

Provides a structured observation that pairs a rendered RGBA image with
published world/entity info. Reward is the delta of ``state.score`` per step.
``terminated`` is ``True`` on win, ``truncated`` on lose.

ImageObservation schema (see docs for full details):

```python
{
    "image": np.ndarray(H,W,4),
    "info": {
        "world": {...},
        "agent": {...},
    }
}
```

or ``GridObservation`` if ``observation_type="grid"``.

Usage:

```python
from grid_universe.env import GridUniverseEnv
from grid_universe.examples.maze import generate as maze_generate

env = GridUniverseEnv(initial_state_fn=maze_generate, width=9, height=9, seed=123)
```

Customization hooks:
    * ``initial_state_fn``: Provide a callable that returns a ``World``.
    * ``render_image_map`` / resolution let you swap assets or resolution.

The environment is purposely *not* vectorized; wrap externally if needed.
"""

import gymnasium as gym
from gymnasium import spaces

import numpy as np
from collections.abc import Callable
from copy import deepcopy
from enum import StrEnum, auto
from typing import Any, Literal, TypedDict, cast
from numpy.typing import NDArray

from PIL.Image import Image as PILImage

from grid_universe.core.app import App
from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.plugins.agent.actions import WaitAction
from grid_universe.plugins.agent.api import submit_agent_action
from grid_universe.plugins.agent.components import Agent
from grid_universe.plugins.doorkey.actions import UseKeyAction
from grid_universe.plugins.movement.actions import MoveAction
from grid_universe.plugins.observation_grid.resources import GridObservation
from grid_universe.plugins.observation_info import (
    InfoEntity,
    InfoWorld,
    ObservationInfo,
)
from grid_universe.plugins.observation_image.resources import ImageObservationConfig
from grid_universe.plugins.pickup.actions import PickupAction
from grid_universe.plugins.position.resources import GridConfig
from grid_universe.plugins.score.resources import Score
from grid_universe.plugins.terminal.resources import TerminalState
from grid_universe.plugins.observation_image import (
    DEFAULT_ASSET_ROOT,
    DEFAULT_RESOLUTION,
    DEFAULT_IMAGE_MAP,
    ImageMap,
    RenderedImage,
)
from grid_universe.builder import (
    AppBuilder,
    MovementName,
    ObjectiveNames,
    default_bundles,
)

EnvObservationName = Literal["grid", "image"]


class Action(StrEnum):
    """Fixed discrete action adapter used by the Gymnasium environment."""

    UP = auto()
    DOWN = auto()
    LEFT = auto()
    RIGHT = auto()
    USE_KEY = auto()
    PICK_UP = auto()
    WAIT = auto()


def to_plugin_action(action: object) -> object:
    if not isinstance(action, Action):
        return action
    match action:
        case Action.UP:
            return MoveAction("up")
        case Action.DOWN:
            return MoveAction("down")
        case Action.LEFT:
            return MoveAction("left")
        case Action.RIGHT:
            return MoveAction("right")
        case Action.PICK_UP:
            return PickupAction()
        case Action.USE_KEY:
            return UseKeyAction()
        case Action.WAIT:
            return WaitAction()
    raise ValueError(f"Unsupported action: {action}")


class StateInfo(TypedDict):
    world: InfoWorld
    agent: InfoEntity


class ImageObservation(TypedDict):
    """Top‑level observation returned by the environment.

    image: RGBA image array (H x W x 4, dtype=uint8)
    info: Published world/entity state.
    """

    image: NDArray[np.uint8]
    info: StateInfo


class InfoSpace(spaces.Space[StateInfo]):
    def __init__(self) -> None:
        super().__init__(None, None)

    def sample(
        self, mask: object | None = None, probability: object | None = None
    ) -> StateInfo:
        return {"world": {}, "agent": {}}

    def contains(self, x: object) -> bool:
        if not isinstance(x, dict):
            return False
        world = x.get("world")
        agent = x.get("agent")
        return (
            isinstance(world, dict)
            and all(
                isinstance(key, str) and _is_info_value(value)
                for key, value in world.items()
            )
            and isinstance(agent, dict)
            and all(
                isinstance(key, str) and _is_info_value(value)
                for key, value in agent.items()
            )
        )


def _is_info_value(value: object) -> bool:
    if value is None or isinstance(value, str | int | float | bool):
        return True
    if isinstance(value, tuple):
        return all(_is_info_value(item) for item in value)
    if isinstance(value, dict):
        return all(
            isinstance(key, str) and _is_info_value(nested)
            for key, nested in value.items()
        )
    return False


class GridUniverseEnv(gym.Env[ImageObservation | GridObservation, np.integer]):
    """Gymnasium ``Env`` implementation for the Grid Universe."""

    metadata = {"render_modes": ["human", "rgb_array"]}

    def __init__(
        self,
        initial_state_fn: Callable[..., World],
        render_mode: str = "rgb_array",
        render_resolution: int = DEFAULT_RESOLUTION,
        render_image_map: ImageMap = DEFAULT_IMAGE_MAP,
        render_asset_root: str = DEFAULT_ASSET_ROOT,
        observation_type: EnvObservationName = "image",
        movement: MovementName = "cardinal",
        objectives: ObjectiveNames = ("exit",),
        **kwargs: Any,
    ):
        """Create a new environment instance.

        Args:
            render_mode (str): "rgb_array" to return PIL image frames, "human" to open a window.
            render_resolution (int): Width (pixels) of rendered image (height derived).
            render_image_map (ImageMap): Mapping of ``(appearance_name, properties)`` to asset paths.
            initial_state_fn: Callable returning an initial ``World``.
            **kwargs: Forwarded to ``initial_state_fn`` (e.g., size, densities, seed).
        """
        if observation_type not in {"image", "grid"}:
            raise ValueError(
                f"Unsupported observation_type '{observation_type}'. "
                f"Expected 'image' or 'grid'."
            )
        if render_mode not in self.metadata["render_modes"]:
            raise ValueError(
                f"Unsupported render_mode '{render_mode}'. "
                f"Expected one of {self.metadata['render_modes']}."
            )

        self._observation_type: EnvObservationName = observation_type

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
        self._app = self._build_app(movement, objectives)

        self.observation_space = self._build_observation_space()

        # Actions
        self.action_space = spaces.Discrete(len(Action))

        # Initialize first episode
        self.reset()

    def _build_observation_space(self) -> spaces.Space[Any]:
        if self._observation_type == "grid":
            # GridObservation is an arbitrary Python object, so Gymnasium cannot
            # express its full shape as a standard space.
            return spaces.Discrete(1)

        render_width = self._render_resolution
        render_height = (self._render_resolution * self.height) // self.width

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
                    "info": InfoSpace(),
                }
            ),
        )

    @property
    def grid_observation(self) -> GridObservation:
        """Return the current symbolic grid observation."""
        assert self.state is not None, (
            "Environment state is not initialized. Call reset() to initialize."
        )
        return deepcopy(self.state.resources.get(GridObservation))

    def reset(
        self, *, seed: int | None = None, options: dict[str, object] | None = None
    ) -> tuple[ImageObservation | GridObservation, dict[str, object]]:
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
        initial_state = self._initial_state_fn(**state_kwargs)
        if not isinstance(initial_state, World):
            raise TypeError(
                f"initial_state_fn must return World; got {type(initial_state)!r}"
            )
        self.state = initial_state
        self._app.reset(self.state)
        grid = self.state.resources.get(GridConfig)
        self.width = grid.width
        self.height = grid.height
        self.observation_space = self._build_observation_space()
        try:
            self.agent_id = next(iter(self.state.components(Agent)))
        except StopIteration:
            raise ValueError("Generated initial state has no agent defined.")
        return self._get_obs(), {}

    def step(
        self, action: np.integer | int | Action
    ) -> tuple[
        ImageObservation | GridObservation, float, bool, bool, dict[str, object]
    ]:
        """Apply one environment step.

        Args:
            action (int | np.integer | Action): Integer index (or ``Action`` enum
                member) selecting an action from the discrete action space.

        Returns:
            Tuple[ImageObservation, float, bool, bool, dict]: ``(observation, reward, terminated, truncated, info)``.
        """
        assert self.state is not None and self.agent_id is not None
        prev_score = self.state.resources.get(Score).value
        submit_agent_action(
            self.state,
            self.agent_id,
            to_plugin_action(self._coerce_action(action)),
        )
        self._app.step(self.state)
        terminal = self.state.resources.get(TerminalState)
        reward = float(self.state.resources.get(Score).value - prev_score)
        return self._get_obs(), reward, terminal.win, terminal.lose, {}

    def render(self, mode: str | None = None) -> PILImage | None:  # type: ignore
        """Render the current state.

        Args:
            mode (str | None): "human" to display, "rgb_array" to return PIL image. Defaults to
                the instance's configured render mode.
        """
        render_mode = mode or self._render_mode
        assert self.state is not None
        if not self.state.resources.has(RenderedImage):
            raise RuntimeError("render() requires image observation")
        rendered = self.state.resources.get(RenderedImage)
        image = rendered.image
        assert image is not None
        if render_mode == "human":
            image.show()
            return None
        elif render_mode == "rgb_array":
            return image
        else:
            raise NotImplementedError(f"Render mode '{render_mode}' not supported.")

    def state_info(self) -> StateInfo:
        """Return structured ``info`` sub-dict used in observations."""
        assert self.state is not None and self.agent_id is not None
        info = self.state.resources.get(ObservationInfo)
        return {
            "world": dict(info.world),
            "agent": dict(info.entities[self.agent_id]),
        }

    def _get_obs(self) -> ImageObservation | GridObservation:
        """Internal helper constructing the observation per observation_type.

        observation_type="image": returns ImageObservation (dict with image + info)
        observation_type="grid": returns a symbolic ``GridObservation``.
        """
        assert self.state is not None and self.agent_id is not None
        if self._observation_type == "grid":
            return self.grid_observation

        rendered = self.state.resources.get(RenderedImage)
        assert rendered.array is not None
        return cast(
            ImageObservation,
            {
                "image": rendered.array,
                "info": self.state_info(),
            },
        )

    def _coerce_action(self, action: np.integer | int | Action) -> Action:
        if isinstance(action, Action):
            return action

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

        return list(Action)[action_index]

    def _build_app(self, movement: MovementName, objectives: ObjectiveNames) -> App:
        builder = AppBuilder().use(
            default_bundles(
                movement_name=movement,
                objective_names=objectives,
                observation_name=self._observation_type,
            )
        )
        if self._observation_type == "image":
            resolution = self._render_resolution
            image_map = self._render_image_map
            asset_root = self._render_asset_root

            def configure(config: ImageObservationConfig) -> None:
                config.enabled = True
                config.resolution = resolution
                config.image_map = image_map
                config.asset_root = asset_root

            builder.configure_resource(ImageObservationConfig, configure)
        return builder.build()

    def close(self) -> None:
        pass

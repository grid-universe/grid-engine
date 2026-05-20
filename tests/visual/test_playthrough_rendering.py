from collections.abc import Callable, Sequence
from pathlib import Path
from typing import cast

import numpy as np
from numpy.typing import NDArray
from PIL import Image

from grid_universe.env import Action
from grid_universe.core.world import World
from grid_universe.env import GridUniverseEnv, ImageObservation
from grid_universe.builder import ObjectiveNames, WorldBuilder


FIXTURE_ROOT = Path(__file__).parent / "fixtures"


def _combined_plugin_world(seed: int = 1) -> World:
    builder = WorldBuilder(8, 3).with_seed(seed).with_turn_limit(20)
    builder.add_agent((0, 1), health=5)
    builder.add_coin((0, 1), reward=5)
    builder.add_core((0, 1), required=True)
    builder.add_key((0, 1), "red")
    builder.add_speed_boost((0, 1), move_budget=2, usage=1)
    builder.add_immunity((0, 1), usage=1)
    builder.add_door((1, 1), "red")
    builder.add_hazard((2, 1), "spike", damage=3)
    first_portal = builder.add_portal((3, 1)).last_entity_id
    builder.add_portal((5, 1), pair=first_portal)
    builder.add_exit((6, 1))
    builder.add_box((6, 1))
    return builder.build()


def _phasing_world(seed: int = 2) -> World:
    builder = WorldBuilder(3, 1).with_seed(seed).with_turn_limit(10)
    builder.add_agent((0, 0))
    builder.add_phasing((0, 0), usage=1)
    builder.add_door((1, 0), "missing")
    builder.add_exit((2, 0))
    return builder.build()


def _slippery_world(seed: int = 3) -> World:
    builder = WorldBuilder(5, 3).with_seed(seed).with_turn_limit(10)
    builder.add_agent((1, 1))
    builder.add_wall((4, 1))
    builder.add_exit((4, 2))
    return builder.build()


def _capture_frames(
    build_world: Callable[..., World],
    actions: Sequence[Action],
    *,
    render_resolution: int,
    movement: str = "cardinal",
    objectives: ObjectiveNames = ("exit",),
) -> list[NDArray[np.uint8]]:
    env = GridUniverseEnv(
        initial_state_fn=build_world,
        observation_type="image",
        movement=movement,
        objectives=objectives,
        render_resolution=render_resolution,
    )
    obs, _ = env.reset()
    frames = [_image_frame(obs)]
    for action in actions:
        obs, _, _, _, _ = env.step(action)
        frames.append(_image_frame(obs))
    return frames


def _image_frame(obs: object) -> NDArray[np.uint8]:
    assert isinstance(obs, dict)
    image_obs = cast(ImageObservation, obs)
    return image_obs["image"]


def _expected_frame(path: Path) -> NDArray[np.uint8]:
    with Image.open(path) as image:
        return np.asarray(image.convert("RGBA"))


def _write_frame(path: Path, frame: NDArray[np.uint8]) -> None:
    Image.fromarray(frame).save(path)


def _assert_frames_match(
    case_name: str,
    frames: Sequence[NDArray[np.uint8]],
    tmp_path: Path,
) -> None:
    fixture_dir = FIXTURE_ROOT / case_name
    assert fixture_dir.is_dir(), f"missing visual fixture directory: {fixture_dir}"
    fixture_paths = sorted(fixture_dir.glob("frame_*.png"))
    assert len(fixture_paths) == len(frames)

    for index, (actual, fixture_path) in enumerate(zip(frames, fixture_paths)):
        expected = _expected_frame(fixture_path)
        if expected.shape != actual.shape or not np.array_equal(expected, actual):
            case_tmp = tmp_path / case_name
            case_tmp.mkdir(parents=True, exist_ok=True)
            _write_frame(case_tmp / f"frame_{index:03d}_expected.png", expected)
            _write_frame(case_tmp / f"frame_{index:03d}_actual.png", actual)
            if expected.shape == actual.shape:
                diff = np.abs(actual.astype(np.int16) - expected.astype(np.int16))
                _write_frame(
                    case_tmp / f"frame_{index:03d}_diff.png",
                    diff.astype(np.uint8),
                )
        assert np.array_equal(expected, actual), (
            f"visual frame changed for {case_name} frame {index}; "
            f"debug images written under {tmp_path}"
        )


def test_combined_plugin_playthrough_visual_regression(tmp_path: Path) -> None:
    frames = _capture_frames(
        _combined_plugin_world,
        [
            Action.PICK_UP,
            Action.USE_KEY,
            Action.RIGHT,
            Action.RIGHT,
            Action.RIGHT,
        ],
        render_resolution=80,
        objectives=("collect", "exit"),
    )

    _assert_frames_match("combined_plugin_playthrough", frames, tmp_path)


def test_phasing_playthrough_visual_regression(tmp_path: Path) -> None:
    frames = _capture_frames(
        _phasing_world,
        [
            Action.PICK_UP,
            Action.RIGHT,
            Action.RIGHT,
        ],
        render_resolution=60,
    )

    _assert_frames_match("phasing_playthrough", frames, tmp_path)


def test_slippery_movement_visual_regression(tmp_path: Path) -> None:
    frames = _capture_frames(
        _slippery_world,
        [Action.RIGHT],
        render_resolution=50,
        movement="slippery",
    )

    _assert_frames_match("slippery_movement", frames, tmp_path)

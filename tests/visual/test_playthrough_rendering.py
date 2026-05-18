from collections.abc import Callable, Sequence
from pathlib import Path
from typing import cast

import numpy as np
from numpy.typing import NDArray
from PIL import Image

from grid_universe.env import Action
from grid_universe.core.world import World
from grid_universe.env import GridUniverseEnv, ImageObservation
from grid_universe.gridstate.convert import to_world
from grid_universe.gridstate.factories import (
    create_agent,
    create_box,
    create_coin,
    create_core,
    create_door,
    create_exit,
    create_hazard,
    create_immunity_effect,
    create_key,
    create_phasing_effect,
    create_portal,
    create_speed_boost_effect,
    create_wall,
)
from grid_universe.gridstate.gridstate import GridState, ObjectiveNames


FIXTURE_ROOT = Path(__file__).parent / "fixtures"


def _combined_plugin_level(seed: int = 1) -> World:
    gridstate = GridState(
        8,
        3,
        movement="cardinal",
        objectives=("collect", "exit"),
        seed=seed,
        turn_limit=20,
        step_cost=0,
    )
    gridstate.add((0, 1), create_agent(health=5))
    gridstate.add((0, 1), create_coin(reward=5))
    gridstate.add((0, 1), create_core(required=True))
    gridstate.add((0, 1), create_key("red"))
    gridstate.add((0, 1), create_speed_boost_effect(move_budget=2, usage=1))
    gridstate.add((0, 1), create_immunity_effect(usage=1))
    gridstate.add((1, 1), create_door("red"))
    gridstate.add((2, 1), create_hazard("spike", damage=3))
    first_portal = create_portal()
    second_portal = create_portal(pair=first_portal)
    gridstate.add((3, 1), first_portal)
    gridstate.add((5, 1), second_portal)
    gridstate.add((6, 1), create_exit())
    gridstate.add((6, 1), create_box())
    return to_world(gridstate)


def _phasing_level(seed: int = 2) -> World:
    gridstate = GridState(
        3,
        1,
        movement="cardinal",
        objectives=("exit",),
        seed=seed,
        turn_limit=10,
        step_cost=0,
    )
    gridstate.add((0, 0), create_agent())
    gridstate.add((0, 0), create_phasing_effect(usage=1))
    gridstate.add((1, 0), create_door("missing"))
    gridstate.add((2, 0), create_exit())
    return to_world(gridstate)


def _slippery_level(seed: int = 3) -> World:
    gridstate = GridState(
        5,
        3,
        movement="slippery",
        objectives=("exit",),
        seed=seed,
        turn_limit=10,
        step_cost=0,
    )
    gridstate.add((1, 1), create_agent())
    gridstate.add((4, 1), create_wall())
    gridstate.add((4, 2), create_exit())
    return to_world(gridstate)


def _capture_frames(
    build_level: Callable[..., World],
    actions: Sequence[Action],
    *,
    render_resolution: int,
    movement: str = "cardinal",
    objectives: ObjectiveNames = ("exit",),
) -> list[NDArray[np.uint8]]:
    env = GridUniverseEnv(
        initial_state_fn=build_level,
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
        _combined_plugin_level,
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
        _phasing_level,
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
        _slippery_level,
        [Action.RIGHT],
        render_resolution=50,
        movement="slippery",
    )

    _assert_frames_match("slippery_movement", frames, tmp_path)

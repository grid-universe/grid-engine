#!/usr/bin/env python3

from __future__ import annotations

import argparse
import cProfile
import io
import pstats
import random
import time
from dataclasses import dataclass
from typing import Iterator

from grid_universe.builder import default_app
from grid_universe.env import Action, to_plugin_action
from grid_universe.examples.maze import generate
from grid_universe.plugins.agent.components import Agent
from grid_universe.plugins.agent.resources import AgentAction
from grid_universe.plugins.observation_image import ImageRenderer
from grid_universe.plugins.terminal.resources import TerminalState


def _action_stream(rng: random.Random) -> Iterator[Action]:
    actions = list(Action)
    while True:
        yield rng.choice(actions)


@dataclass(frozen=True)
class EpisodeResult:
    steps: int
    terminal_resets: int


def _episode_seed(seed: int | None, episode_index: int, reset_index: int) -> int | None:
    if seed is None:
        return None
    return seed + episode_index + (reset_index * 1_000_000)


def _run_episode(
    *,
    width: int,
    height: int,
    steps: int,
    seed: int | None,
    action_seed: int | None,
    episode_index: int,
    render_every: int,
    renderer: ImageRenderer | None,
) -> EpisodeResult:
    reset_index = 0
    state = generate(
        width=width,
        height=height,
        seed=_episode_seed(seed, episode_index, reset_index),
    )
    app = default_app(objectives=("collect", "exit"))
    app.reset(state)
    agent_id = next(iter(state.components(Agent)))
    rng = random.Random(
        action_seed + episode_index if action_seed is not None else (seed or 0)
    )
    actions = _action_stream(rng)

    step_count = 0
    terminal_resets = 0
    for _ in range(steps):
        action = next(actions)
        state.resources.set(
            AgentAction,
            AgentAction(to_plugin_action(action), agent_id),
        )
        app.step(state)
        step_count += 1
        if render_every > 0 and (step_count % render_every == 0):
            if renderer is not None:
                _ = renderer.render(state)
        terminal = state.resources.get(TerminalState)
        if terminal.win or terminal.lose:
            terminal_resets += 1
            reset_index += 1
            state = generate(
                width=width,
                height=height,
                seed=_episode_seed(seed, episode_index, reset_index),
            )
            app = default_app(objectives=("collect", "exit"))
            app.reset(state)
            agent_id = next(iter(state.components(Agent)))
    return EpisodeResult(step_count, terminal_resets)


def perf_profile(
    *,
    width: int,
    height: int,
    steps: int,
    seed: int | None,
    action_seed: int | None,
    episodes: int,
    render_every: int,
    render_resolution: int,
    sort_by: str,
    top: int,
    out: str,
) -> str:
    profiler = cProfile.Profile()
    started_at = time.perf_counter()
    profiler.enable()
    renderer = ImageRenderer(resolution=render_resolution) if render_every > 0 else None
    total_steps = 0
    terminal_resets = 0
    for i in range(episodes):
        result = _run_episode(
            width=width,
            height=height,
            steps=steps,
            seed=seed,
            action_seed=action_seed,
            episode_index=i,
            render_every=render_every,
            renderer=renderer,
        )
        total_steps += result.steps
        terminal_resets += result.terminal_resets
    profiler.disable()
    elapsed = time.perf_counter() - started_at

    profiler.dump_stats(out)

    stream = io.StringIO()
    stats = pstats.Stats(profiler, stream=stream).sort_stats(sort_by)
    stats.print_stats(top)

    summary = (
        f"Episodes: {episodes}\n"
        f"Steps per episode: {steps}\n"
        f"Total steps: {total_steps}\n"
        f"Terminal resets: {terminal_resets}\n"
        f"Profiled wall time: {elapsed:.6f}s\n"
        f"Profiled steps/sec: {total_steps / elapsed:.2f}\n"
        f"Profiled usec/step: {elapsed / total_steps * 1_000_000:.2f}\n"
        f"Profile saved to: {out}\n\n"
    )
    return summary + stream.getvalue()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Profile Grid Universe App.step() to identify bottlenecks."
    )
    parser.add_argument("--width", type=int, default=15)
    parser.add_argument("--height", type=int, default=15)
    parser.add_argument("--steps", type=int, default=500)
    parser.add_argument("--episodes", type=int, default=5)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--action-seed", type=int, default=0)
    parser.add_argument(
        "--render-every",
        type=int,
        default=5,
        help="Render every N steps (0 disables rendering).",
    )
    parser.add_argument(
        "--render-resolution",
        type=int,
        default=256,
        help="Image render resolution when rendering is enabled.",
    )
    parser.add_argument(
        "--sort",
        dest="sort_by",
        default="cumtime",
        choices=["cumtime", "tottime", "ncalls"],
    )
    parser.add_argument("--top", type=int, default=40)
    parser.add_argument("--out", type=str, default="profile.pstats")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    report = perf_profile(
        width=args.width,
        height=args.height,
        steps=args.steps,
        seed=args.seed,
        action_seed=args.action_seed,
        episodes=args.episodes,
        render_every=args.render_every,
        render_resolution=args.render_resolution,
        sort_by=args.sort_by,
        top=args.top,
        out=args.out,
    )
    print(report)


if __name__ == "__main__":
    main()

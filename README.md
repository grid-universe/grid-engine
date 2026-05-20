# Grid Engine

> A deterministic, strongly typed ECS gridworld engine for puzzle games,
> agent environments, and turn-based simulation prototypes.

Grid Engine is the engine package in Grid Universe. It combines a small
Entity-Component-System runtime with composable, extensible plugins for
gameplay mechanics and observations, procedural world builders, and a
Gymnasium wrapper.

<p align="center">
  <a href="docs/">Docs</a> |
  <a href="LICENSE">MIT License</a>
</p>

<p align="center">
  <img alt="Python 3.13+" src="https://img.shields.io/badge/python-3.13%2B-blue" />
  <img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-green" />
  <img alt="Types: mypy strict" src="https://img.shields.io/badge/types-mypy%20strict-informational" />
  <img alt="Lint: Ruff" src="https://img.shields.io/badge/lint-ruff-ff69b4" />
  <img alt="Docs: MkDocs Material" src="https://img.shields.io/badge/docs-mkdocs%20material-374151" />
</p>

## Features

- **Composable and extensible plugins**: build apps from focused gameplay and
  observation plugins, swap mechanic variants, and extend the engine with your
  own plugin bundles.
- **Small ECS core**: `World`, typed component stores, resources, messages,
  intents, deferred commands, and deterministic system schedules.
- **Composable mechanics**: movement variants, objectives, scoring, pickup,
  inventory, doors/keys, portals, pushing, damage, loss rules, AI, and effects.
- **Builder API**: `WorldBuilder` for common entities and `AppBuilder` for
  plugin bundles.
- **Gymnasium ready**: `GridEngineEnv` exposes a 7-action discrete action space,
  reward deltas, terminal/truncation state, and image or grid observations.
- **Deterministic examples**: maze generators and curated gameplay worlds.

## Installation

Grid Engine requires Python 3.13 or newer.

```bash
pip install -e .
```

For local development:

```bash
pip install -e ".[dev,doc]"
```

## Quick Start

Create a world with the builder, create an app with the default plugin bundle,
then reset and step the world.

```python
from grid_engine.builder import AppBuilder, WorldBuilder, default_bundles
from grid_engine.plugins.agent.components import Agent
from grid_engine.plugins.agent.api import submit_agent_action
from grid_engine.plugins.movement.actions import MoveAction
from grid_engine.plugins.score.resources import Score
from grid_engine.plugins.terminal.resources import TerminalState

world = (
    WorldBuilder(5, 5)
    .with_seed(123)
    .with_step_cost(1)
    .add_agent((1, 1))
    .add_exit((3, 3))
    .build()
)

app = AppBuilder().use(default_bundles()).build()
app.reset(world)

agent_id = next(iter(world.components(Agent)))
submit_agent_action(world, agent_id, MoveAction("right"))
app.step(world)

score = world.resources.get(Score).value
terminal = world.resources.get(TerminalState)
print(score, terminal.win, terminal.lose)
```

Generate a procedural maze instead:

```python
from grid_engine.builder import default_app
from grid_engine.examples.maze import generate
from grid_engine.plugins.agent.components import Agent
from grid_engine.plugins.agent.api import submit_agent_action
from grid_engine.plugins.movement.actions import MoveAction

world = generate(width=9, height=9, seed=42)
app = default_app(objectives=("collect", "exit"))
app.reset(world)

agent_id = next(iter(world.components(Agent)))
submit_agent_action(world, agent_id, MoveAction("down"))
app.step(world)
```

Use the Gymnasium wrapper for RL-style loops:

```python
from grid_engine.env import Action, GridEngineEnv
from grid_engine.examples.maze import generate

env = GridEngineEnv(
    initial_state_fn=generate,
    width=7,
    height=7,
    seed=7,
    observation_type="image",
)

obs, info = env.reset()
obs, reward, terminated, truncated, info = env.step(Action.UP)
```

Set `observation_type="grid"` to receive a symbolic `GridObservation` resource
instead of an image observation.

## Core Model

`World` owns integer entity IDs, component stores keyed by component type,
singleton resources, a message bus, an intent bus, and a command queue. Systems
read and write the world in-place. Structural changes that should occur after a
system runs are normally queued through `world.commands`.

`App` owns the plugin-built schedule. Call `app.reset(world)` before stepping a
world; then call `submit_agent_action(...)` and `app.step(world)` for each turn.

The step pipeline is:

1. `STEP_START`: reset per-step resources and guard terminal/dead-agent states.
2. `ACTION`: consume agent input, collect action intents, and run AI systems.
3. `RESOLVE`: resolve movement, blocking, overlap, portals, damage, objectives,
   terminal intents, and movement continuations.
4. `STEP_END`: apply costs, advance clocks, and tick time-limited effects.
5. `CLEANUP`: apply usage limits and remove entities marked for lifecycle cleanup.
6. `FINALIZE`: publish metadata and build observation/rendering resources.

## Built-In Bundles

`default_bundles()` installs the common gameplay stack:

- Movement: one of `cardinal`, `wraparound`, `mirror`, `slippery`, `windy`,
  or `gravity`.
- Objectives: any non-empty combination of `exit`, `collect`, `unlock`, `push`.
- Mechanics: score, pickup, inventory, doors, portals, pushing, damage, agent
  death loss, turn limit loss, speed boost, phasing, immunity, patrol AI,
  greedy chase AI, path chase AI.
- Observations: `none`, `grid`, or `image`.

For smaller apps, compose explicit bundles:

```python
from grid_engine.builder import AppBuilder, movement, objectives, score

app = AppBuilder().use(
    movement("cardinal"),
    objectives("exit"),
    score(),
).build()
```

## Project Layout

```text
grid_engine/
  core/          # App, World, scheduler, commands, resources, messages, intents
  builder/       # AppBuilder, WorldBuilder, plugin bundle helpers
  env.py         # Gymnasium environment wrapper and discrete action adapter
  plugins/       # Composable gameplay and observation plugins
  examples/      # Maze generator, curated worlds, cipher objective helpers
  assets/        # Bundled image asset packs
tests/           # Core, plugin, integration, and visual tests
docs/            # MkDocs documentation
```

## Development

```bash
ruff format .
ruff check . --fix
mypy grid_engine
pytest
mkdocs serve
```

The codebase is intentionally direct: keep mechanics in focused plugins, derive
randomness from explicit seeds, use typed dataclasses for components/resources,
and prefer small reusable helpers over broad abstractions.

## License

MIT. See [LICENSE](LICENSE).

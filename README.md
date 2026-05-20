# Grid Engine

> A deterministic Entity-Component-System gridworld for games, agents, and rapid
> research prototypes.

Grid Universe is a small, strongly typed Python engine for turn-based grid
worlds. It combines an ECS simulation core, a grid-centric state representation,
a Gymnasium environment wrapper, procedural examples, and a Pillow/NumPy
renderer. Built-in mechanics include movement variants, portals, keys and
doors, pushable boxes, hazards, enemies, power-ups, rewards, costs, and
objective registries.

<p align="center">
  <a href="https://grid-universe.github.io/grid-universe/">Docs</a> |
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

- **ECS core** – Fast component stores with explicit clone or in-place stepping
- **Deterministic** – Procedural generation and rendering derive randomness from explicit seeds
- **Fast iteration** – Direct ECS stepping with optional builder helpers
- **Rich mechanics** – Portals, keys/doors, pushables, hazards, enemies, powerups (speed, immunity, phasing)
- **RL ready** – Gymnasium env with image obs, structured info, 7-action discrete space
- **Procedural** – Maze generator with configurable density
- **Extensible** – Add or replace mechanics through focused plugins

---

## Contents

[Hello World](#hello-world) • [Installation](#installation) • [Quick Start](#quick-start) • [ECS Tick Order](#ecs-tick-order) • [Extending](#extending) • [Development](#development)

---

## Hello World

Minimal procedural usage:

```python
from grid_engine.examples.maze import generate
from grid_engine.env import Action, to_plugin_action
from grid_engine.plugins.agent.components import Agent
from grid_engine.plugins.agent.resources import AgentAction
from grid_engine.plugins.clock.resources import Clock
from grid_engine.plugins.score.resources import Score
from grid_engine.plugins.terminal.resources import TerminalState
from grid_engine.builder import AppBuilder, default_bundles

world = generate(width=6, height=6, seed=0)
agent_id = next(iter(world.components(Agent)))
app = AppBuilder().use(*default_bundles()).build()
app.reset(world)

for action in [Action.RIGHT, Action.DOWN, Action.PICK_UP]:
    world.resources.set(AgentAction, AgentAction(to_plugin_action(action), agent_id))
    app.step(world)

score = world.resources.get(Score).value
turn = world.resources.get(Clock).turn
terminal = world.resources.get(TerminalState)
print(score, turn, terminal.win, terminal.lose)
```

More examples below. Full API documentation is available at https://grid-universe.github.io/grid-engine/.

---

## Installation

Grid Universe requires Python 3.13 or newer.

```bash
pip install -e .
pip install -e ".[dev]"
pip install -e ".[doc]"
```

## Quick Start

Run a procedural maze directly through the simulation step function:

```python
from grid_engine.examples.maze import generate
from grid_engine.env import Action, to_plugin_action
from grid_engine.plugins.agent.components import Agent
from grid_engine.plugins.agent.resources import AgentAction
from grid_engine.builder import AppBuilder, default_bundles

world = generate(width=7, height=7, seed=42)
agent_id = next(iter(world.components(Agent)))
world.resources.set(AgentAction, AgentAction(to_plugin_action(Action.UP), agent_id))
app = AppBuilder().use(*default_bundles()).build()
app.reset(world)
app.step(world)
```

**Manual World**
```python
from grid_engine.builder import AppBuilder, WorldBuilder, movement, objectives, score

world = (
  WorldBuilder(5, 5)
  .with_seed(123)
  .with_step_cost(1)
  .add_agent((1, 1))
  .add_exit((3, 3))
  .build()
)

app = AppBuilder().use(movement("cardinal"), objectives("exit"), score()).build()
app.reset(world)
```

Use the Gymnasium wrapper for RL-style loops:

```python
from grid_engine.env import GridEngineEnv
from grid_engine.examples.maze import generate

env = GridEngineEnv(initial_state_fn=generate, width=7, height=7, seed=7)
obs, info = env.reset()
obs, reward, terminated, truncated, info = env.step(0)  # Action.UP
```

Set `observation_type="gridstate"` to receive a symbolic `GridState` instead of
an RGBA image observation.

## Core Concepts

`State` stores component dictionaries keyed by integer entity IDs. Systems
mutate `State` and a per-step `StepContext`, keeping the reverse position index
in sync through `set_position_component` and `remove_position_component`.

`App.step(world)` advances a world in place. Consumers that need immutable
snapshots should clone the world before stepping it.

The action pipeline runs in this order:

1. `STEP_START` – refresh indexes, reset per-step resources, and run terminal guards
2. `ACTION` – inject agent input and AI intents
3. `RESOLVE` – resolve movement, overlap, interaction, damage, objectives, and score
4. `STEP_END` – tick clocks/status and evaluate end-of-step loss rules
5. `CLEANUP` – remove entities marked for lifecycle cleanup
6. `FINALIZE` – update observation resources for env/app consumers

Entities are integer IDs, components live in typed stores, structural mutations flow through deferred commands, and plugins communicate through resources, intents, and messages.

---

**Movements**: `cardinal`, `wraparound`, `slippery`, `windy`, `gravity`, `mirror`

**Objectives**: `exit`, `collect`, `unlock`, `push`. Pass multiple objectives, for example `("collect", "exit")`, to require all of them.

**Loss Rules**: `loss_agent_death()` and `loss_turn_limit()` are explicit app bundles. `default_bundles()` installs both.

Texture maps in `IMAGE_MAP_REGISTRY`: `imagen1`, `kenney`, `futurama`.

## Project Layout

## Extending

- **Movement**: Add a focused movement plugin that emits or resolves movement intents.
- **Objective**: Add a focused objective plugin that maintains its own objective state; the base objective plugin aggregates enabled objectives into terminal win state.
- **Loss**: Add a focused `loss_*` plugin that maps one failure condition into terminal loss.
- **Component**: Keep plugin-owned component dataclasses in that plugin.
- **System**: Register systems in the relevant schedule with explicit ordering.
- **Observation**: Add or extend observation plugins that write resources during `FINALIZE`.

**Rules**: derive randomness from explicit seeds; update positions through
position intents/messages; no global state.



---

## Structure

```
grid_engine/
  step.py                     # Thin world step wrapper
  actions.py                  # Action enum
  core/                       # App, scheduler, world, commands, resources, messages, intents
  env.py                      # Gymnasium wrapper
  plugins/                    # Self-contained gameplay and observation plugins
  examples/                   # maze.py, gameplay_worlds.py, cipher_objective_worlds.py
  assets/                     # Texture packs
tests/, docs/, scripts/
```

## Development

```bash
pytest                    # tests
ruff format . && ruff check . --fix  # lint
mypy grid_engine        # types
mkdocs serve              # docs at http://127.0.0.1:8000
```

**Principles**: determinism, composable plugins, explicit dependencies, clear state-update boundaries.

---

## License

MIT. See [LICENSE](LICENSE).

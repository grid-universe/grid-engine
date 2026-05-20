# Grid Universe

Grid Universe is a turn-based, grid-based game engine and Gym-compatible environment. It uses an ECS `World` for simulation and keeps source/loading concerns outside the default runtime. The engine is organized around small plugins for agent input, AI decisions, movement rules, push, portals, damage, status, rewards/costs, objectives, interactions, and observations.

`App.step(world)` advances an ECS world in place. Environment-facing consumers such as `GridUniverseEnv` own their action adapters and observation resources.

It’s designed for:

- building puzzle/gridworld games with various built-in components.
- RL / AI agent experiments via a Gymnasium wrapper
- teaching and prototyping

## Installation 

Grid Universe depends on Python 3.13+.

```bash
pip install -e .
```

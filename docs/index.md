# Grid Universe

Grid Universe is a turn-based, grid-based game engine and Gym-compatible environment. It uses an ECS `World` for simulation and a `GridState` adapter for authoring/editing. The engine is organized around small plugins for agent input, AI decisions, movement rules, push, portals, damage, status, rewards/costs, objectives, and interaction mechanics, with the renderer remaining as an adapter.

`step()` returns an updated world. By default, it works on a clone of the input world. Use `step(..., in_place=True)` to update the input world directly for performance-sensitive loops.

It’s designed for:

- building puzzle/gridworld games with various built-in components.
- RL / AI agent experiments via a Gymnasium wrapper
- teaching and prototyping

## Installation 

Grid Universe depends on Python 3.13+.

```bash
pip install -e .
```

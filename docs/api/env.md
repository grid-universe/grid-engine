# Environment

`GridEngineEnv` adapts a world factory to Gymnasium. The default action space
has seven actions: up, down, left, right, use key, pick up, and wait.

Image observations contain an RGBA array plus structured `info`. Symbolic
observations are returned by setting `observation_type="grid"`.

```python
from grid_engine.env import Action, GridEngineEnv
from grid_engine.examples.maze import generate

env = GridEngineEnv(initial_state_fn=generate, width=7, height=7, seed=1)
obs, info = env.reset()
obs, reward, terminated, truncated, info = env.step(Action.RIGHT)
```

::: grid_engine.env.GridEngineEnv

::: grid_engine.env.ImageObservation

::: grid_engine.env.StateInfo

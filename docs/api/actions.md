# Actions

The environment accepts integer action indexes or `Action` enum members and
converts them into plugin action dataclasses. Direct ECS users can submit plugin
actions with `submit_agent_action(world, agent_id, action)`.

## Environment Adapter

::: grid_engine.env.Action

::: grid_engine.env.to_plugin_action

## Plugin Actions

::: grid_engine.plugins.movement.actions.MoveAction

::: grid_engine.plugins.movement.actions.action_delta

::: grid_engine.plugins.pickup.actions.PickupAction

::: grid_engine.plugins.doorkey.actions.UseKeyAction

::: grid_engine.plugins.agent.actions.WaitAction

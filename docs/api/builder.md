# Builders

The builder layer is the preferred public entrypoint for ordinary usage.
`WorldBuilder` creates a ready-to-reset `World`; `AppBuilder` composes plugin
bundles into a finalized `App`.

## World Builder

`WorldBuilder` configures grid resources and adds common entity archetypes:
agents, walls, exits, coins, cores, keys, doors, portals, boxes, monsters,
hazards, and power-ups.

::: grid_engine.builder.WorldBuilder

## App Builder

`AppBuilder` starts with the fundamental plugins required by normal gameplay
and accepts plugin classes or bundle tuples via `use(...)`.

::: grid_engine.builder.AppBuilder

::: grid_engine.builder.default_app

## Bundle Helpers

Use bundle helpers when you want explicit mechanics instead of the full default
stack.

::: grid_engine.builder.default_bundles

::: grid_engine.builder.movement

::: grid_engine.builder.objectives

::: grid_engine.builder.observation

::: grid_engine.builder.score

::: grid_engine.builder.pickup

::: grid_engine.builder.inventory

::: grid_engine.builder.doors

::: grid_engine.builder.portals

::: grid_engine.builder.pushing

::: grid_engine.builder.damage

::: grid_engine.builder.powerups

::: grid_engine.builder.ai

::: grid_engine.builder.loss_agent_death

::: grid_engine.builder.loss_turn_limit

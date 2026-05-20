# Core Runtime

The core runtime is intentionally small. `World` stores ECS state, `App`
executes finalized plugin schedules, and transient communication flows through
messages, intents, and deferred commands.

## World

::: grid_engine.core.world.World

## App

::: grid_engine.core.app.App

::: grid_engine.core.app.AppError

## Scheduling

::: grid_engine.core.schedule.Schedule

::: grid_engine.core.schedule.SystemSpec

::: grid_engine.core.schedule.Scheduler

::: grid_engine.core.schedule.StopStep

::: grid_engine.core.schedule.ScheduleError

## Runtime Stores

::: grid_engine.core.resources.Resources

::: grid_engine.core.resources.ResourceError

::: grid_engine.core.messages.MessageBus

::: grid_engine.core.intents.IntentBus

::: grid_engine.core.commands.Commands

::: grid_engine.core.commands.Command

## Entities

`EntityID` is an alias for `int`.

::: grid_engine.core.entity.EntityAllocator

## Plugins

::: grid_engine.core.plugin.Plugin

::: grid_engine.core.plugin.DeclarativePlugin

::: grid_engine.core.plugin.PluginError

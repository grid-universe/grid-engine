from dataclasses import dataclass

from grid_universe.plugins.lifecycle.intents import RemoveEntityIntent
from grid_universe.plugins.effect.components import Status, TimeLimit, UsageLimit
from grid_universe.plugins.effect.intents import (
    GrantEffectIntent,
    UseEffectIntent,
)
from grid_universe.plugins.effect.resources import PreviousStatuses, EffectUses
from grid_universe.plugins.effect.systems import (
    apply_effect_uses_system,
    grant_effects_system,
    prepare_effect_uses_system,
    snapshot_status_system,
    effect_cleanup_system,
    effect_tick_system,
)
from tests.plugins.helpers import add_entity, make_world


@dataclass(frozen=True)
class SampleEffect:
    pass


def test_snapshot_status_system_records_current_statuses() -> None:
    world = make_world()
    entity_id = add_entity(world, None, Status({9}))

    snapshot_status_system(world)

    assert world.resources.get(PreviousStatuses).values == {entity_id: Status({9})}


def test_effect_tick_system_decrements_time_limited_previous_effects() -> None:
    world = make_world()
    effect_id = add_entity(world, None, SampleEffect(), TimeLimit(2))
    add_entity(world, None, Status({effect_id}))
    snapshot_status_system(world)

    effect_tick_system(world)

    assert world.get(effect_id, TimeLimit) == TimeLimit(1)


def test_effect_tick_system_does_not_decrement_usage_limits() -> None:
    world = make_world()
    effect_id = add_entity(world, None, SampleEffect(), UsageLimit(2))
    add_entity(world, None, Status({effect_id}))
    snapshot_status_system(world)

    effect_tick_system(world)

    assert world.get(effect_id, UsageLimit) == UsageLimit(2)


def test_status_effect_use_system_applies_claimed_usage_limits() -> None:
    world = make_world()
    effect_id = add_entity(world, None, SampleEffect(), UsageLimit(2))
    world.intents.emit(UseEffectIntent(effect_id=effect_id))
    world.intents.emit(UseEffectIntent(effect_id=effect_id))

    apply_effect_uses_system(world)

    assert world.get(effect_id, UsageLimit) == UsageLimit(0)
    assert world.resources.get(EffectUses).effect_ids == []


def test_prepare_effect_uses_system_clears_claims() -> None:
    world = make_world()
    world.resources.get(EffectUses).effect_ids.append(7)

    prepare_effect_uses_system(world)

    assert world.resources.get(EffectUses).effect_ids == []


def test_grant_effects_system_adds_valid_effect_to_status() -> None:
    world = make_world()
    source_id = add_entity(world)
    holder_id = add_entity(world, None, Status(set()))
    world.intents.emit(GrantEffectIntent(holder_id, source_id, (SampleEffect(),)))

    grant_effects_system(world)
    world.commands.apply()

    status = world.get(holder_id, Status)
    assert status is not None
    effect_id = next(iter(status.effect_ids))
    assert world.get(effect_id, SampleEffect) == SampleEffect()


def test_grant_effects_system_ignores_missing_status_and_invalid_effects() -> None:
    world = make_world()
    missing_status_id = add_entity(world)
    expired_source_id = add_entity(world, None, TimeLimit(0))
    holder_id = add_entity(world, None, Status(set()))
    world.intents.emit(
        GrantEffectIntent(missing_status_id, expired_source_id, (SampleEffect(),))
    )
    world.intents.emit(
        GrantEffectIntent(holder_id, expired_source_id, (SampleEffect(),))
    )

    grant_effects_system(world)

    assert world.get(holder_id, Status) == Status(set())


def test_effect_cleanup_system_removes_expired_and_orphaned_effects() -> None:
    world = make_world()
    expired_id = add_entity(world, None, SampleEffect(), TimeLimit(0))
    orphaned_id = 999
    holder_id = add_entity(world, None, Status({expired_id, orphaned_id}))

    effect_cleanup_system(world)

    assert world.get(holder_id, Status) == Status(set())
    assert set(world.intents.get(RemoveEntityIntent)) == {
        RemoveEntityIntent(expired_id),
        RemoveEntityIntent(orphaned_id),
    }


def test_effect_cleanup_system_keeps_unchanged_status_component() -> None:
    world = make_world()
    effect_id = add_entity(world, None, SampleEffect(), TimeLimit(1))
    status = Status({effect_id})
    holder_id = add_entity(world, None, status)

    effect_cleanup_system(world)

    assert world.get(holder_id, Status) is status
    assert world.intents.get(RemoveEntityIntent) == []

from grid_universe.plugins.effect_immunity.components import Immunity
from grid_universe.plugins.lifecycle.intents import RemoveEntityIntent
from grid_universe.plugins.status.components import Status, TimeLimit, UsageLimit
from grid_universe.plugins.status.intents import (
    GrantStatusEffectIntent,
    UseStatusEffectIntent,
)
from grid_universe.plugins.status.resources import PreviousStatuses, StatusEffectUses
from grid_universe.plugins.status.systems import (
    apply_status_effect_uses_system,
    grant_status_effects_system,
    prepare_status_effect_uses_system,
    snapshot_status_system,
    status_cleanup_system,
    status_tick_system,
)
from tests.plugins.helpers import add_entity, make_world


def test_snapshot_status_system_records_current_statuses() -> None:
    world = make_world()
    entity_id = add_entity(world, None, Status({9}))

    snapshot_status_system(world)

    assert world.resources.get(PreviousStatuses).values == {entity_id: Status({9})}


def test_status_tick_system_decrements_time_limited_previous_effects() -> None:
    world = make_world()
    effect_id = add_entity(world, None, Immunity(), TimeLimit(2))
    add_entity(world, None, Status({effect_id}))
    snapshot_status_system(world)

    status_tick_system(world)

    assert world.get(effect_id, TimeLimit) == TimeLimit(1)


def test_status_tick_system_does_not_decrement_usage_limits() -> None:
    world = make_world()
    effect_id = add_entity(world, None, Immunity(), UsageLimit(2))
    add_entity(world, None, Status({effect_id}))
    snapshot_status_system(world)

    status_tick_system(world)

    assert world.get(effect_id, UsageLimit) == UsageLimit(2)


def test_status_effect_use_system_applies_claimed_usage_limits() -> None:
    world = make_world()
    effect_id = add_entity(world, None, Immunity(), UsageLimit(2))
    world.intents.emit(UseStatusEffectIntent(effect_id=effect_id))
    world.intents.emit(UseStatusEffectIntent(effect_id=effect_id))

    apply_status_effect_uses_system(world)

    assert world.get(effect_id, UsageLimit) == UsageLimit(0)
    assert world.resources.get(StatusEffectUses).effect_ids == []


def test_prepare_status_effect_uses_system_clears_claims() -> None:
    world = make_world()
    world.resources.get(StatusEffectUses).effect_ids.append(7)

    prepare_status_effect_uses_system(world)

    assert world.resources.get(StatusEffectUses).effect_ids == []


def test_grant_status_effects_system_adds_valid_effect_to_status() -> None:
    world = make_world()
    effect_id = add_entity(world, None, Immunity())
    holder_id = add_entity(world, None, Status(set()))
    world.intents.emit(GrantStatusEffectIntent(holder_id, effect_id))

    grant_status_effects_system(world)

    assert world.get(holder_id, Status) == Status({effect_id})


def test_grant_status_effects_system_ignores_missing_status_and_invalid_effects() -> (
    None
):
    world = make_world()
    missing_status_id = add_entity(world)
    expired_effect_id = add_entity(world, None, Immunity(), TimeLimit(0))
    holder_id = add_entity(world, None, Status(set()))
    world.intents.emit(GrantStatusEffectIntent(missing_status_id, expired_effect_id))
    world.intents.emit(GrantStatusEffectIntent(holder_id, expired_effect_id))

    grant_status_effects_system(world)

    assert world.get(holder_id, Status) == Status(set())


def test_status_cleanup_system_removes_expired_and_orphaned_effects() -> None:
    world = make_world()
    expired_id = add_entity(world, None, Immunity(), TimeLimit(0))
    orphaned_id = 999
    holder_id = add_entity(world, None, Status({expired_id, orphaned_id}))

    status_cleanup_system(world)

    assert world.get(holder_id, Status) == Status(set())
    assert set(world.intents.get(RemoveEntityIntent)) == {
        RemoveEntityIntent(expired_id),
        RemoveEntityIntent(orphaned_id),
    }

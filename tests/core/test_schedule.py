import pytest

from grid_universe.core.app import App
from grid_universe.core.schedule import Schedule, ScheduleError, Scheduler, SystemSpec
from grid_universe.core.world import World


def run_schedule(app: App, schedule: Schedule, world: World | None = None) -> None:
    app.finalize()
    app.scheduler.run(schedule, world or World())


def test_scheduler_orders_system_dependencies() -> None:
    app = App()
    calls: list[str] = []

    app.add_system("third", lambda world: calls.append("third"), Schedule.ACTION)
    app.add_system(
        "first",
        lambda world: calls.append("first"),
        Schedule.ACTION,
        before={"second"},
    )
    app.add_system(
        "second",
        lambda world: calls.append("second"),
        Schedule.ACTION,
        after={"first"},
        before={"third"},
    )

    run_schedule(app, Schedule.ACTION)

    assert calls == ["first", "second", "third"]


def test_system_spec_normalizes_ordering_edges() -> None:
    spec = SystemSpec(
        "system",
        lambda world: None,
        Schedule.ACTION,
        after={"before_system"},
        before={"after_system"},
    )

    assert spec.after == frozenset({"before_system"})
    assert spec.before == frozenset({"after_system"})


def test_scheduler_rejects_duplicate_system_ids_within_schedule() -> None:
    app = App()
    app.add_system("duplicate", lambda world: None, Schedule.ACTION)

    with pytest.raises(ScheduleError, match="Duplicate"):
        app.add_system("duplicate", lambda world: None, Schedule.ACTION)


def test_scheduler_allows_same_system_id_in_different_schedules() -> None:
    app = App()
    calls: list[str] = []
    app.add_system("shared", lambda world: calls.append("action"), Schedule.ACTION)
    app.add_system("shared", lambda world: calls.append("cleanup"), Schedule.CLEANUP)

    run_schedule(app, Schedule.ACTION)
    app.scheduler.run(Schedule.CLEANUP, World())

    assert calls == ["action", "cleanup"]


def test_scheduler_empty_schedule_is_noop() -> None:
    run_schedule(App(), Schedule.ACTION)


def test_scheduler_rejects_missing_dependencies() -> None:
    app = App()
    app.add_system(
        "lonely",
        lambda world: None,
        Schedule.ACTION,
        after={"missing"},
    )

    with pytest.raises(ScheduleError, match="missing"):
        run_schedule(app, Schedule.ACTION)


def test_scheduler_rejects_cycles() -> None:
    app = App()
    app.add_system("a", lambda world: None, Schedule.ACTION, after={"b"})
    app.add_system("b", lambda world: None, Schedule.ACTION, after={"a"})

    with pytest.raises(ScheduleError, match="Cycle"):
        run_schedule(app, Schedule.ACTION)


def test_scheduler_rejects_additions_after_finalize_and_finalize_is_idempotent() -> (
    None
):
    scheduler = Scheduler()
    scheduler.add_system("system", lambda world: None, Schedule.ACTION)

    scheduler.finalize()
    scheduler.finalize()

    with pytest.raises(ScheduleError, match="after scheduler is finalized"):
        scheduler.add_system("other", lambda world: None, Schedule.ACTION)


def test_scheduler_handles_duplicate_dependency_edges_once() -> None:
    app = App()
    calls: list[str] = []

    app.add_system("a", lambda world: calls.append("a"), Schedule.ACTION)
    app.add_system(
        "b",
        lambda world: calls.append("b"),
        Schedule.ACTION,
        after={"a"},
    )
    app.add_system(
        "c",
        lambda world: calls.append("c"),
        Schedule.ACTION,
        after={"a"},
        before={"b"},
    )
    app.add_system(
        "d",
        lambda world: calls.append("d"),
        Schedule.ACTION,
        after={"a", "c"},
        before={"b"},
    )

    run_schedule(app, Schedule.ACTION)

    assert calls == ["a", "c", "d", "b"]


def test_scheduler_handles_duplicate_before_edge_created_by_after_dependency() -> None:
    app = App()
    calls: list[str] = []

    app.add_system("b", lambda world: calls.append("b"), Schedule.ACTION, after={"a"})
    app.add_system("a", lambda world: calls.append("a"), Schedule.ACTION, before={"b"})

    run_schedule(app, Schedule.ACTION)

    assert calls == ["a", "b"]

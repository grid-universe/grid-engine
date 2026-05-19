from dataclasses import dataclass
from typing import ClassVar

from grid_universe.core.intents import IntentBus
from grid_universe.core.schedule import Schedule


@dataclass(frozen=True)
class SampleIntent:
    schedule: ClassVar[Schedule] = Schedule.ACTION

    value: int


@dataclass(frozen=True)
class OtherIntent:
    schedule: ClassVar[Schedule] = Schedule.RESOLVE

    value: int


def test_intent_bus_gets_intents_without_consuming_them() -> None:
    bus = IntentBus()
    bus.emit(SampleIntent(1))

    intents = bus.get(SampleIntent)
    intents.append(SampleIntent(2))

    assert bus.get(SampleIntent) == [SampleIntent(1)]
    assert bus.has_pending(Schedule.ACTION)
    assert not bus.has_pending(Schedule.RESOLVE)


def test_intent_bus_drain_consumes_only_requested_type() -> None:
    bus = IntentBus()
    bus.emit(SampleIntent(1))
    bus.emit(OtherIntent(2))

    assert bus.drain(SampleIntent) == [SampleIntent(1)]
    assert bus.get(SampleIntent) == []
    assert bus.get(OtherIntent) == [OtherIntent(2)]
    assert not bus.has_pending(Schedule.ACTION)
    assert bus.has_pending(Schedule.RESOLVE)


def test_intent_bus_clear_consumes_all_intents() -> None:
    bus = IntentBus()
    bus.emit(SampleIntent(1))

    bus.clear()

    assert not bus.has_pending(Schedule.ACTION)
    assert bus.get(SampleIntent) == []

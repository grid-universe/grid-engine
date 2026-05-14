from dataclasses import dataclass

from grid_universe.core.events import EventBus


@dataclass(frozen=True)
class SampleEvent:
    value: int


def test_event_bus_gets_events_without_consuming_them() -> None:
    bus = EventBus()
    bus.emit(SampleEvent(1))

    events = bus.get(SampleEvent)
    events.append(SampleEvent(2))

    assert bus.get(SampleEvent) == [SampleEvent(1)]


def test_event_bus_read_tracks_each_reader_independently() -> None:
    bus = EventBus()
    bus.emit(SampleEvent(1))

    assert bus.read(SampleEvent, "reader.a") == [SampleEvent(1)]
    assert bus.read(SampleEvent, "reader.a") == []
    assert bus.read(SampleEvent, "reader.b") == [SampleEvent(1)]

    bus.emit(SampleEvent(2))

    assert bus.read(SampleEvent, "reader.a") == [SampleEvent(2)]
    assert bus.read(SampleEvent, "reader.b") == [SampleEvent(2)]


def test_event_bus_clear_resets_readers() -> None:
    bus = EventBus()
    bus.emit(SampleEvent(1))
    assert bus.read(SampleEvent, "reader") == [SampleEvent(1)]

    bus.clear()
    bus.emit(SampleEvent(2))

    assert bus.read(SampleEvent, "reader") == [SampleEvent(2)]


def test_event_bus_clear_consumes_all_events() -> None:
    bus = EventBus()
    bus.emit(SampleEvent(1))
    bus.emit("other")

    bus.clear()

    assert bus.get(SampleEvent) == []
    assert bus.get(str) == []

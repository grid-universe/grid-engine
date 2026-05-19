from dataclasses import dataclass

from grid_universe.core.messages import MessageBus


@dataclass(frozen=True)
class SampleMessage:
    value: int


def test_message_bus_gets_messages_without_consuming_them() -> None:
    bus = MessageBus()
    bus.emit(SampleMessage(1))

    messages = bus.get(SampleMessage)
    messages.append(SampleMessage(2))

    assert bus.get(SampleMessage) == [SampleMessage(1)]


def test_message_bus_read_tracks_each_reader_independently() -> None:
    bus = MessageBus()
    bus.emit(SampleMessage(1))

    assert bus.read(SampleMessage, "reader.a") == [SampleMessage(1)]
    assert bus.read(SampleMessage, "reader.a") == []
    assert bus.read(SampleMessage, "reader.b") == [SampleMessage(1)]

    bus.emit(SampleMessage(2))

    assert bus.read(SampleMessage, "reader.a") == [SampleMessage(2)]
    assert bus.read(SampleMessage, "reader.b") == [SampleMessage(2)]


def test_message_bus_clear_resets_readers() -> None:
    bus = MessageBus()
    bus.emit(SampleMessage(1))
    assert bus.read(SampleMessage, "reader") == [SampleMessage(1)]

    bus.clear()
    bus.emit(SampleMessage(2))

    assert bus.read(SampleMessage, "reader") == [SampleMessage(2)]


def test_message_bus_clear_consumes_all_messages() -> None:
    bus = MessageBus()
    bus.emit(SampleMessage(1))
    bus.emit("other")

    bus.clear()

    assert bus.get(SampleMessage) == []
    assert bus.get(str) == []

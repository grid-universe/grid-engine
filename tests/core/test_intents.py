from dataclasses import dataclass

from grid_universe.core.intents import IntentBus, StopStepIntent


@dataclass(frozen=True)
class SampleIntent:
    value: int


def test_intent_bus_gets_intents_without_consuming_them() -> None:
    bus = IntentBus()
    bus.emit(SampleIntent(1))

    intents = bus.get(SampleIntent)
    intents.append(SampleIntent(2))

    assert bus.get(SampleIntent) == [SampleIntent(1)]
    assert bus.has_any()


def test_intent_bus_drain_consumes_only_requested_type() -> None:
    bus = IntentBus()
    bus.emit(SampleIntent(1))
    bus.emit("other")

    assert bus.drain(SampleIntent) == [SampleIntent(1)]
    assert bus.get(SampleIntent) == []
    assert bus.get(str) == ["other"]
    assert bus.has_any()


def test_intent_bus_clear_consumes_all_intents() -> None:
    bus = IntentBus()
    bus.emit(SampleIntent(1))

    bus.clear()

    assert not bus.has_any()


def test_stop_step_intent_is_a_marker_intent() -> None:
    assert StopStepIntent() == StopStepIntent()

from grid_universe.core.app import App
from grid_universe.core.schedule import Schedule
from grid_universe.core.world import World
from grid_universe.plugins.metadata.plugin import MetadataPlugin


def test_metadata_plugin_provides_ordering_barrier() -> None:
    calls: list[str] = []
    app = App()
    app.add_plugin(MetadataPlugin())
    app.add_system(
        "test.publisher",
        lambda world: calls.append("publisher"),
        Schedule.FINALIZE,
        before={"grid.metadata.ready"},
    )
    app.add_system(
        "test.consumer",
        lambda world: calls.append("consumer"),
        Schedule.FINALIZE,
        after={"grid.metadata.ready"},
    )

    world = World()

    app.finalize()
    app.reset(world)

    assert calls == ["publisher", "consumer"]

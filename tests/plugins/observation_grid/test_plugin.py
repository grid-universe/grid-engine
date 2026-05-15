from grid_universe.core.app import App
from grid_universe.examples.gameplay_levels import build_level_basic_movement
from grid_universe.plugins.observation_grid.plugin import ObservationGridPlugin
from grid_universe.plugins.observation_grid.resources import GridObservation


def test_observation_grid_plugin_registers_finalize_system() -> None:
    app = App()
    app.add_plugin(ObservationGridPlugin())
    world = build_level_basic_movement()

    app.finalize()
    app.reset(world)

    observation = world.resources.get(GridObservation)
    assert observation.width == 7
    assert observation.height == 5
    assert len(observation.grid) == 7

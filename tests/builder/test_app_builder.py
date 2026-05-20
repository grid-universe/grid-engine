from typing import ClassVar

import pytest

from grid_universe.builder import (
    AppBuilder,
    ai,
    clock,
    damage,
    default_app,
    doors,
    inventory,
    loss_agent_death,
    loss_turn_limit,
    movement,
    objectives,
    observation,
    pickup,
    portals,
    powerups,
    pushing,
    score,
)
from grid_universe.builder import WorldBuilder
from grid_universe.core.app import App
from grid_universe.core.plugin import Plugin
from grid_universe.plugins.appearance.plugin import AppearancePlugin
from grid_universe.plugins.blocking.plugin import BlockingPlugin
from grid_universe.plugins.clock.plugin import ClockPlugin
from grid_universe.plugins.damage.plugin import DamagePlugin
from grid_universe.plugins.doorkey.plugin import DoorKeyPlugin
from grid_universe.plugins.effect_immunity.plugin import ImmunityPlugin
from grid_universe.plugins.effect_phasing.plugin import PhasingPlugin
from grid_universe.plugins.effect_speed_boost.plugin import SpeedBoostPlugin
from grid_universe.plugins.inventory.plugin import InventoryPlugin
from grid_universe.plugins.loss_agent_death.plugin import AgentDeathLossPlugin
from grid_universe.plugins.loss_turn_limit.plugin import TurnLimitLossPlugin
from grid_universe.plugins.movement_cardinal.plugin import CardinalMovementPlugin
from grid_universe.plugins.movement_windy.plugin import WindyMovementPlugin
from grid_universe.plugins.objective_collect.plugin import CollectObjectivePlugin
from grid_universe.plugins.objective_exit.plugin import ExitObjectivePlugin
from grid_universe.plugins.objective_unlock.plugin import UnlockObjectivePlugin
from grid_universe.plugins.observation_grid.plugin import ObservationGridPlugin
from grid_universe.plugins.observation_image.plugin import ObservationImagePlugin
from grid_universe.plugins.observation_image.resources import ImageObservationConfig
from grid_universe.plugins.observation_info.plugin import ObservationInfoPlugin
from grid_universe.plugins.pickup.plugin import PickupPlugin
from grid_universe.plugins.portal.plugin import PortalPlugin
from grid_universe.plugins.score.plugin import PickupRewardPlugin, ScorePlugin
from grid_universe.plugins.overlap.plugin import OverlapPlugin
from grid_universe.plugins.push.plugin import PushPlugin


class CountingPlugin(Plugin):
    created: ClassVar[int] = 0

    def __init__(self) -> None:
        type(self).created += 1

    def build(self, app: App) -> None:
        pass


def test_app_builder_installs_selected_mechanic_bundles() -> None:
    app = (
        AppBuilder()
        .use(
            movement("windy"),
            objectives("collect", "exit"),
            score(),
            pickup(),
            inventory(),
            doors(),
            portals(),
            pushing(),
            damage(),
            loss_agent_death(),
            loss_turn_limit(),
            powerups("speed_boost", "phasing", "immunity"),
            ai("patrol"),
            observation("image"),
        )
        .build()
    )

    assert app.has_plugin(WindyMovementPlugin)
    assert app.has_plugin(CollectObjectivePlugin)
    assert app.has_plugin(ExitObjectivePlugin)
    assert app.has_plugin(BlockingPlugin)
    assert app.has_plugin(PickupPlugin)
    assert app.has_plugin(InventoryPlugin)
    assert app.has_plugin(DoorKeyPlugin)
    assert app.has_plugin(PortalPlugin)
    assert app.has_plugin(PushPlugin)
    assert app.has_plugin(DamagePlugin)
    assert app.has_plugin(AgentDeathLossPlugin)
    assert app.has_plugin(TurnLimitLossPlugin)
    assert app.has_plugin(SpeedBoostPlugin)
    assert app.has_plugin(PhasingPlugin)
    assert app.has_plugin(ImmunityPlugin)
    assert app.has_plugin(ObservationInfoPlugin)
    assert app.has_plugin(ObservationImagePlugin)


def test_fundamental_plugins_exclude_score() -> None:
    app = AppBuilder().use(movement("cardinal"), objectives("exit")).build()

    assert app.has_plugin(BlockingPlugin)
    assert app.has_plugin(OverlapPlugin)
    assert not app.has_plugin(ScorePlugin)
    assert not app.has_plugin(PickupRewardPlugin)


def test_score_bundle_installs_score_plugins() -> None:
    app = AppBuilder().use(movement("cardinal"), objectives("exit"), score()).build()

    assert app.has_plugin(ScorePlugin)
    assert app.has_plugin(PickupRewardPlugin)


def test_clock_bundle_installs_clock_plugin() -> None:
    app = AppBuilder().use(movement("cardinal"), objectives("exit"), clock()).build()

    assert app.has_plugin(ClockPlugin)


def test_mechanic_bundles_expose_focused_plugin_groups() -> None:
    pickup_plugins = pickup()
    assert PickupPlugin in pickup_plugins
    assert PickupRewardPlugin not in pickup_plugins

    exit_objective_plugins = objectives("exit")
    assert exit_objective_plugins == (ExitObjectivePlugin,)

    unlock_objective_plugins = objectives("unlock")
    assert unlock_objective_plugins == (UnlockObjectivePlugin,)

    phasing_powerup_plugins = powerups("phasing")
    assert phasing_powerup_plugins == (PhasingPlugin,)

    agent_death_loss_plugins = loss_agent_death()
    assert agent_death_loss_plugins == (AgentDeathLossPlugin,)

    turn_limit_loss_plugins = loss_turn_limit()
    assert turn_limit_loss_plugins == (TurnLimitLossPlugin,)

    image_observation_plugins = observation("image")
    assert AppearancePlugin in image_observation_plugins
    assert ObservationInfoPlugin in image_observation_plugins
    assert ObservationImagePlugin in image_observation_plugins


def test_app_builder_installs_plugin_dependencies_automatically() -> None:
    class DependencyPlugin(Plugin):
        def build(self, app: App) -> None:
            pass

    class DependentPlugin(Plugin):
        dependencies: ClassVar[tuple[type[Plugin], ...]] = (DependencyPlugin,)

        def build(self, app: App) -> None:
            pass

    app = (
        AppBuilder()
        .use(
            movement("cardinal"),
            objectives("exit"),
            DependentPlugin,
        )
        .build()
    )

    assert app.has_plugin(DependentPlugin)
    assert app.has_plugin(DependencyPlugin)


def test_app_builder_deduplicates_plugins_before_installing() -> None:
    CountingPlugin.created = 0

    (
        AppBuilder()
        .use(
            movement("cardinal"),
            objectives("exit"),
            CountingPlugin,
            (CountingPlugin,),
        )
        .build()
    )

    assert CountingPlugin.created == 1


def test_app_builder_configures_render_resources() -> None:
    world_builder = WorldBuilder(2, 1)
    world_builder.add_agent((0, 0))
    world_builder.add_exit((1, 0))
    world = world_builder.build()
    app = (
        AppBuilder()
        .use(
            movement("cardinal"),
            objectives("exit"),
            observation("image"),
        )
        .configure_resource(
            ImageObservationConfig,
            lambda config: setattr(config, "resolution", 72),
        )
        .build()
    )

    app.reset(world)

    assert world.resources.get(ImageObservationConfig).resolution == 72


def test_app_builder_requires_exactly_one_movement() -> None:
    with pytest.raises(ValueError, match="exactly one movement plugin; got none"):
        AppBuilder().use(objectives("exit")).build()

    with pytest.raises(ValueError, match="exactly one movement plugin"):
        AppBuilder().use(
            movement("cardinal"),
            movement("windy"),
            objectives("exit"),
        ).build()


def test_app_builder_requires_at_least_one_objective() -> None:
    with pytest.raises(ValueError, match="at least one objective plugin"):
        AppBuilder().use(movement("cardinal")).build()


def test_app_builder_supports_multiple_objective_groups() -> None:
    app = (
        AppBuilder()
        .use(
            movement("cardinal"),
            objectives("exit"),
            objectives("collect"),
        )
        .build()
    )

    assert app.has_plugin(ExitObjectivePlugin)
    assert app.has_plugin(CollectObjectivePlugin)


def test_variant_bundles_reject_empty_or_duplicate_selections() -> None:
    with pytest.raises(ValueError, match="objectives requires at least one selection"):
        objectives()
    with pytest.raises(ValueError, match="Duplicate objective: exit"):
        objectives("exit", "exit")
    with pytest.raises(ValueError, match="powerups requires at least one selection"):
        powerups()
    with pytest.raises(ValueError, match="Duplicate powerup: immunity"):
        powerups("immunity", "immunity")
    with pytest.raises(ValueError, match="ai requires at least one selection"):
        ai()
    with pytest.raises(ValueError, match="Duplicate ai: patrol"):
        ai("patrol", "patrol")
    with pytest.raises(ValueError, match="Unsupported observation"):
        observation("invalid")  # type: ignore[arg-type]


def test_default_app_cache_includes_observation_selection() -> None:
    grid_app = default_app(observation="grid")
    image_app = default_app(observation="image")

    assert grid_app.has_plugin(ObservationGridPlugin)
    assert not grid_app.has_plugin(ObservationImagePlugin)
    assert image_app.has_plugin(ObservationImagePlugin)
    assert not image_app.has_plugin(ObservationGridPlugin)
    assert grid_app.has_plugin(CardinalMovementPlugin)

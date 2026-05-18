from grid_universe.core.world import World
from grid_universe.plugins.damage.intents import DamageIntent, MitigateDamageIntent
from grid_universe.plugins.effect.components import Status
from grid_universe.plugins.effect.commands import (
    collect_effect_powerups,
    publish_effect_metadata,
)
from grid_universe.plugins.effect.commands import use_effect
from grid_universe.plugins.effect_immunity.components import GrantsImmunity, Immunity


def collect_immunity_powerups_system(world: World) -> None:
    collect_effect_powerups(
        world,
        reader_id="grid.effect.immunity.collect",
        grant_type=GrantsImmunity,
        make_effect=lambda _grant: Immunity(),
    )


def mitigate_immune_damage_system(world: World) -> None:
    for intent in world.intents.get(DamageIntent):
        status = world.get(intent.target_id, Status)
        if status is not None and use_effect(world, status, Immunity):
            world.intents.emit(
                MitigateDamageIntent(intent.target_id, intent.damager_id)
            )


def publish_metadata_system(world: World) -> None:
    publish_effect_metadata(
        world,
        grant_type=GrantsImmunity,
        effect_type=Immunity,
        tag="immunity",
        effect_name="IMMUNITY",
    )

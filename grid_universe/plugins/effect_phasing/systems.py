from grid_universe.core.world import World
from grid_universe.plugins.damage.intents import DamageIntent, MitigateDamageIntent
from grid_universe.plugins.effect.components import Status
from grid_universe.plugins.effect.ops import (
    collect_effect_powerups,
    publish_effect_metadata,
)
from grid_universe.plugins.effect.ops import use_effect
from grid_universe.plugins.effect_phasing.components import GrantsPhasing, Phasing
from grid_universe.plugins.movement.intents import BypassMoveIntent, MoveIntent

COLLECT_PHASING_POWERUPS_READER = "grid.effect.phasing.collect"


def collect_phasing_powerups_system(world: World) -> None:
    collect_effect_powerups(
        world,
        reader_id=COLLECT_PHASING_POWERUPS_READER,
        grant_type=GrantsPhasing,
        make_effect=lambda _grant: Phasing(),
    )


def phase_move_intents_system(world: World) -> None:
    for intent in world.intents.get(MoveIntent):
        status = world.get(intent.entity_id, Status)
        if status is not None and use_effect(world, status, Phasing):
            world.intents.emit(BypassMoveIntent(intent.entity_id))


def phase_damage_intents_system(world: World) -> None:
    for intent in world.intents.get(DamageIntent):
        status = world.get(intent.target_id, Status)
        if status is not None and use_effect(world, status, Phasing):
            world.intents.emit(
                MitigateDamageIntent(intent.target_id, intent.damager_id)
            )


def publish_metadata_system(world: World) -> None:
    publish_effect_metadata(
        world,
        grant_type=GrantsPhasing,
        effect_type=Phasing,
        tag="phasing",
        effect_name="PHASING",
    )

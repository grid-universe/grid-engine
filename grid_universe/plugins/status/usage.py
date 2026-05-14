from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.plugins.status.components import Status
from grid_universe.plugins.status.effects import first_effect
from grid_universe.plugins.status.intents import UseStatusEffectIntent


def use_status_effect(
    world: World,
    status: Status,
    effect_types: type[object] | tuple[type[object], ...],
) -> EntityID | None:
    effect_id = first_effect(world, status.effect_ids, effect_types)
    if effect_id is None:
        return None
    world.intents.emit(UseStatusEffectIntent(effect_id))
    return effect_id

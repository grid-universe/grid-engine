from dataclasses import dataclass

from grid_universe.core.entity import EntityID


@dataclass(frozen=True)
class GrantStatusEffectIntent:
    entity_id: EntityID
    effect_id: EntityID


@dataclass(frozen=True)
class UseStatusEffectIntent:
    effect_id: EntityID

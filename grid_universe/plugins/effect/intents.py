from dataclasses import dataclass

from grid_universe.core.entity import EntityID


@dataclass(frozen=True)
class GrantEffectIntent:
    entity_id: EntityID
    effect_id: EntityID


@dataclass(frozen=True)
class UseEffectIntent:
    effect_id: EntityID

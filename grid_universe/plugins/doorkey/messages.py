from dataclasses import dataclass

from grid_universe.core.entity import EntityID


@dataclass(frozen=True)
class EntityUnlocked:
    entity_id: EntityID
    key_id: EntityID

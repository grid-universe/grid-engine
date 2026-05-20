from dataclasses import dataclass

from grid_universe.core.entity import EntityID


@dataclass(frozen=True)
class EntityDied:
    entity_id: EntityID

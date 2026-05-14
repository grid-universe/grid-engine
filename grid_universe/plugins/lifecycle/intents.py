from dataclasses import dataclass

from grid_universe.core.entity import EntityID


@dataclass(frozen=True)
class RemoveEntityIntent:
    entity_id: EntityID

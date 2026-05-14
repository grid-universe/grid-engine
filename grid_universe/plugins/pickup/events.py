from dataclasses import dataclass

from grid_universe.core.entity import EntityID


@dataclass(frozen=True)
class ItemCollected:
    collector_id: EntityID
    item_id: EntityID

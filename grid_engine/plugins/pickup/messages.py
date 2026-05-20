from dataclasses import dataclass

from grid_engine.core.entity import EntityID


@dataclass(frozen=True)
class ItemCollected:
    collector_id: EntityID
    item_id: EntityID

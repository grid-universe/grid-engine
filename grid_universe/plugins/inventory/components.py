from dataclasses import dataclass

from grid_universe.core.entity import EntityID


@dataclass(frozen=True)
class Inventory:
    item_ids: set[EntityID]


@dataclass(frozen=True)
class InventoryItem:
    pass

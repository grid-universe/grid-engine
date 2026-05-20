from dataclasses import dataclass, field

from grid_universe.core.entity import EntityID


@dataclass
class Inventory:
    item_ids: set[EntityID] = field(default_factory=set)


@dataclass(frozen=True)
class InventoryItem:
    pass

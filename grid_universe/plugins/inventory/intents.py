from dataclasses import dataclass

from grid_universe.core.entity import EntityID


@dataclass(frozen=True)
class AddInventoryItemIntent:
    entity_id: EntityID
    item_id: EntityID


@dataclass(frozen=True)
class RemoveInventoryItemIntent:
    entity_id: EntityID
    item_id: EntityID

from dataclasses import dataclass

from grid_universe.core.entity import EntityID


@dataclass(frozen=True)
class EntityOverlapped:
    first_id: EntityID
    second_id: EntityID


@dataclass(frozen=True)
class EntityContacted:
    first_id: EntityID
    second_id: EntityID

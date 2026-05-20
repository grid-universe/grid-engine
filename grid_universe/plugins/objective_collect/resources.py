from dataclasses import dataclass, field

from grid_universe.core.entity import EntityID


@dataclass
class CollectObjectiveState:
    enabled: bool = True
    satisfied: bool = False
    collected_ids: set[EntityID] = field(default_factory=set)

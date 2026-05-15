from dataclasses import dataclass, field
from typing import TypedDict

from grid_universe.core.entity import EntityID

InfoValue = object
InfoEntity = dict[str, InfoValue]
InfoEntities = dict[EntityID, InfoEntity]
InfoWorld = dict[str, InfoValue]


class InfoDict(TypedDict):
    world: InfoWorld
    entities: InfoEntities


@dataclass
class ObservationInfo:
    world: InfoWorld = field(default_factory=dict)
    entities: InfoEntities = field(default_factory=dict)

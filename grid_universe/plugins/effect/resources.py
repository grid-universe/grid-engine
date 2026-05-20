from dataclasses import dataclass, field

from grid_universe.core.entity import EntityID
from grid_universe.plugins.effect.components import Status


@dataclass
class PreviousStatuses:
    values: dict[EntityID, Status] = field(default_factory=dict)


@dataclass
class EffectUses:
    effect_ids: list[EntityID] = field(default_factory=list)

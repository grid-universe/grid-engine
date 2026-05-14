from dataclasses import dataclass, field

from grid_universe.core.entity import EntityID

DamageHit = tuple[EntityID, EntityID]


@dataclass
class DamageHitPairs:
    hit_pairs: set[DamageHit] = field(default_factory=set)


@dataclass
class DamageMitigationPairs:
    mitigated_pairs: set[DamageHit] = field(default_factory=set)

from dataclasses import dataclass

from grid_universe.core.entity import EntityID


@dataclass(frozen=True)
class DamageIntent:
    target_id: EntityID
    damager_id: EntityID
    amount: int
    lethal: bool = False


@dataclass(frozen=True)
class MitigateDamageIntent:
    target_id: EntityID
    damager_id: EntityID

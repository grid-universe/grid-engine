from dataclasses import dataclass

from grid_universe.core.entity import EntityID


@dataclass(frozen=True)
class UnlockIntent:
    agent_id: EntityID
    locked_id: EntityID
    key_id: EntityID

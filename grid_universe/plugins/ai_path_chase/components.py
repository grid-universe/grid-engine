from dataclasses import dataclass

from grid_universe.core.entity import EntityID


@dataclass(frozen=True)
class PathChase:
    target: EntityID | None = None

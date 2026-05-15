from dataclasses import dataclass, field

from grid_universe.core.entity import EntityID


@dataclass(frozen=True)
class Tags:
    values: frozenset[str] = field(default_factory=frozenset)


@dataclass(frozen=True)
class Group:
    name: str
    value: str


@dataclass(frozen=True)
class EntityRef:
    id: EntityID


@dataclass(frozen=True)
class EntityRefs:
    ids: tuple[EntityID, ...] = ()


@dataclass(frozen=True)
class EntityPublishedState:
    values: tuple[tuple[str, object], ...] = ()

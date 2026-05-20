from dataclasses import dataclass


@dataclass(frozen=True)
class Appearance:
    """Rendering appearance metadata."""

    name: str
    priority: int = 0
    icon: bool = False
    background: bool = False


@dataclass(frozen=True)
class DirectionIndicator:
    """Transient visual hint for an entity's latest movement direction."""

    direction: tuple[int, int]
    count: int = 1

from dataclasses import dataclass


@dataclass(frozen=True)
class Appearance:
    """Rendering appearance metadata."""

    name: str
    priority: int = 0
    icon: bool = False
    background: bool = False

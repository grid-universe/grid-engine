from dataclasses import dataclass, field


@dataclass
class WorldPublishedState:
    values: dict[str, object] = field(default_factory=dict)

from dataclasses import dataclass, field

GridValue = object
GridEntity = dict[str, GridValue]
GridCell = tuple[GridEntity, ...]
GridCells = list[list[GridCell]]
GridWorld = dict[str, GridValue]


@dataclass
class GridObservation:
    width: int = 0
    height: int = 0
    world: GridWorld = field(default_factory=dict)
    grid: GridCells = field(default_factory=list)

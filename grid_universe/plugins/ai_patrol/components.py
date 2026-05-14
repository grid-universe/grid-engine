from dataclasses import dataclass

from grid_universe.plugins.movement.actions import (
    DIRECTION_DELTAS,
    OPPOSITE_DIRECTIONS,
    Direction,
)


@dataclass(frozen=True)
class Patrol:
    direction: Direction
    speed: int = 1

    def reversed(self) -> "Patrol":
        return Patrol(
            direction=OPPOSITE_DIRECTIONS[self.direction],
            speed=self.speed,
        )

    @property
    def vector(self) -> tuple[int, int]:
        return DIRECTION_DELTAS[self.direction]

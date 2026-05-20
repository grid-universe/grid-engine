from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.queries import build_position_index, in_bounds
from grid_universe.plugins.position.resources import (
    GridConfig,
    PositionIndex,
    PositionMotion,
    PositionSnapshot,
)

PositionLike = tuple[int, int]


def configure_grid(
    world: World,
    width: int,
    height: int,
    seed: int | None = None,
) -> None:
    if width <= 0 or height <= 0:
        raise ValueError("Grid dimensions must be positive")
    world.resources.set(GridConfig, GridConfig(width, height, seed))
    ensure_position_resources(world)


def ensure_position_resources(world: World) -> None:
    world.resources.get_or_add(PositionIndex)
    world.resources.get_or_add(PositionSnapshot)
    world.resources.get_or_add(PositionMotion)


def refresh_position_index(world: World) -> None:
    ensure_position_resources(world)
    world.resources.get(PositionIndex).index = build_position_index(
        world.components(Position)
    )


def spawn_at(
    world: World,
    position: PositionLike,
    *components: object,
    entity_id: EntityID | None = None,
) -> EntityID:
    component = position_component(world, position)
    return world.spawn(component, *components, entity_id=entity_id)


def position_component(world: World, position: PositionLike) -> Position:
    component = Position(*position)
    grid = world.resources.get(GridConfig)
    if not in_bounds(grid, component):
        raise ValueError(
            f"Position {position} is outside world bounds {grid.width}x{grid.height}"
        )
    return component


__all__ = [
    "PositionLike",
    "configure_grid",
    "ensure_position_resources",
    "position_component",
    "refresh_position_index",
    "spawn_at",
]

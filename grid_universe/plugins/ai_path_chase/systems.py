from itertools import count
from heapq import heappop, heappush

from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.plugins.ai_path_chase.components import PathChase
from grid_universe.plugins.blocking.queries import is_position_blocked_for_entity
from grid_universe.plugins.blocking.resources import OccupancyIndex
from grid_universe.plugins.metadata.commands import (
    add_tag,
)
from grid_universe.plugins.movement.intents import MoveIntent
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.queries import in_bounds
from grid_universe.plugins.position.resources import GridConfig


def path_chase_system(world: World) -> None:
    for entity_id in list(world.components(PathChase)):
        target = _path_chase_next_position(world, entity_id)
        if target is not None:
            world.intents.emit(MoveIntent(entity_id, target))


def publish_metadata_system(world: World) -> None:
    for entity_id in world.components(PathChase):
        add_tag(world, entity_id, "pathfinding")


def _path_chase_next_position(world: World, entity_id: EntityID) -> Position | None:
    chase = world.get(entity_id, PathChase)
    if chase is None or chase.target is None:
        return None
    start = world.get(entity_id, Position)
    goal = world.get(chase.target, Position)
    if start is None or goal is None:
        return None
    return _astar_next_position(world, entity_id, start, goal)


def _astar_next_position(
    world: World,
    entity_id: EntityID,
    start: Position,
    goal: Position,
) -> Position:
    if start == goal:
        return start

    grid = world.resources.get(GridConfig)
    occupancy = world.resources.get(OccupancyIndex)
    frontier: list[tuple[int, int, Position]] = []
    prev: dict[Position, Position] = {}
    cost: dict[Position, int] = {start: 0}
    tiebreaker = count()
    heappush(frontier, (0, next(tiebreaker), start))
    neighbors = [(0, 1), (0, -1), (1, 0), (-1, 0)]

    while frontier:
        _, __, current = heappop(frontier)
        if current == goal:
            break
        for dx, dy in neighbors:
            candidate = Position(current.x + dx, current.y + dy)
            if not in_bounds(grid, candidate) or is_position_blocked_for_entity(
                occupancy, entity_id, candidate
            ):
                continue
            new_cost = cost[current] + 1
            if candidate not in cost or new_cost < cost[candidate]:
                cost[candidate] = new_cost
                priority = (
                    new_cost + abs(candidate.x - goal.x) + abs(candidate.y - goal.y)
                )
                heappush(frontier, (priority, next(tiebreaker), candidate))
                prev[candidate] = current

    if goal not in prev:
        return start
    path: list[Position] = []
    current = goal
    while current != start:
        path.append(current)
        current = prev[current]
    path.reverse()
    return path[0] if path else start

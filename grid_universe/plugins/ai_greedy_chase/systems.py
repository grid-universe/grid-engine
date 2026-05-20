from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.plugins.ai_greedy_chase.components import GreedyChase
from grid_universe.plugins.movement.intents import MoveIntent
from grid_universe.plugins.position.components import Position


def greedy_chase_system(world: World) -> None:
    for entity_id in list(world.components(GreedyChase)):
        target = _greedy_chase_next_position(world, entity_id)
        if target is not None:
            world.intents.emit(MoveIntent(entity_id, target))


def _greedy_chase_next_position(world: World, entity_id: EntityID) -> Position | None:
    chase = world.get(entity_id, GreedyChase)
    if chase is None or chase.target is None:
        return None
    start = world.get(entity_id, Position)
    target = world.get(chase.target, Position)
    if start is None or target is None:
        return None
    dx = target.x - start.x
    dy = target.y - start.y
    actions = [(0, 1), (0, -1), (1, 0), (-1, 0)]
    best_dx, best_dy = max(actions, key=lambda action: action[0] * dx + action[1] * dy)
    return Position(start.x + best_dx, start.y + best_dy)

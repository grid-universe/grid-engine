from grid_universe.core.world import World
from grid_universe.plugins.ai_patrol.components import Patrol
from grid_universe.plugins.movement.events import MoveBlocked
from grid_universe.plugins.movement.intents import MoveIntent
from grid_universe.plugins.position.components import Position


def patrol_system(world: World) -> None:
    for entity_id, motion in sorted(world.components(Patrol).items()):
        position = world.get(entity_id, Position)
        if position is None:
            continue
        dx, dy = motion.vector
        for _ in range(motion.speed):
            target = Position(position.x + dx, position.y + dy)
            world.intents.emit(MoveIntent(entity_id, target))


def patrol_bounce_system(world: World) -> None:
    bounced: set[int] = set()
    patrols = world.components(Patrol)
    for event in world.events.read(MoveBlocked, "grid.ai_patrol.bounce"):
        patrol = patrols.get(event.entity_id)
        if patrol is None or event.entity_id in bounced:
            continue
        patrols[event.entity_id] = patrol.reversed()
        bounced.add(event.entity_id)

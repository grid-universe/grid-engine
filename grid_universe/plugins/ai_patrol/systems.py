from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.plugins.ai_patrol.components import Patrol
from grid_universe.plugins.ai_patrol.resources import PatrolMove, PatrolMoveState
from grid_universe.plugins.movement.events import MoveBlocked, MoveSucceeded
from grid_universe.plugins.movement.intents import MoveIntent
from grid_universe.plugins.position.components import Position


def start_patrol_moves_system(world: World) -> None:
    state = world.resources.get(PatrolMoveState)
    state.pending.clear()

    for entity_id, motion in sorted(world.components(Patrol).items()):
        position = world.get(entity_id, Position)
        if position is None or motion.speed <= 0:
            continue
        state.pending[entity_id] = PatrolMove(remaining_steps=motion.speed)
        _emit_patrol_move(world, entity_id, position)


def continue_patrol_moves_system(world: World) -> None:
    state = world.resources.get(PatrolMoveState)

    for event in world.events.read(MoveSucceeded, "grid.ai_patrol.continue_moves"):
        move = state.pending.get(event.entity_id)
        if move is None:
            continue
        remaining_steps = move.remaining_steps - 1
        if remaining_steps <= 0:
            state.pending.pop(event.entity_id, None)
            continue
        state.pending[event.entity_id] = PatrolMove(remaining_steps)
        _emit_patrol_move(world, event.entity_id, event.to_position)


def bounce_blocked_patrols_system(world: World) -> None:
    state = world.resources.get(PatrolMoveState)
    bounced: set[EntityID] = set()
    patrols = world.components(Patrol)
    for event in world.events.read(MoveBlocked, "grid.ai_patrol.bounce_blocked"):
        patrol = patrols.get(event.entity_id)
        if patrol is None or event.entity_id in bounced:
            continue
        patrols[event.entity_id] = patrol.reversed()
        state.pending.pop(event.entity_id, None)
        bounced.add(event.entity_id)


def _emit_patrol_move(world: World, entity_id: EntityID, position: Position) -> None:
    patrol = world.get(entity_id, Patrol)
    if patrol is None:
        return
    dx, dy = patrol.vector
    world.intents.emit(
        MoveIntent(entity_id, Position(position.x + dx, position.y + dy))
    )

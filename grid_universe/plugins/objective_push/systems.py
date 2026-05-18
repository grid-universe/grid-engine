from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.plugins.objective.commands import (
    register_objective_state,
)
from grid_universe.plugins.objective_push.components import PushGoal
from grid_universe.plugins.objective_push.resources import PushObjectiveState
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.queries import entities_with_components_at
from grid_universe.plugins.push.components import Pushable


def evaluate_push_objective_system(world: World) -> None:
    state = world.resources.get(PushObjectiveState)
    if not state.enabled:
        state.satisfied = False
        return
    pushable_ids = set(world.components(Pushable))
    state.satisfied = bool(pushable_ids) and all(
        _is_at_push_goal(world, entity_id) for entity_id in pushable_ids
    )


def _is_at_push_goal(world: World, entity_id: EntityID) -> bool:
    position = world.get(entity_id, Position)
    if position is None:
        return False
    return bool(entities_with_components_at(world, position, PushGoal))


def publish_state_system(world: World) -> None:
    register_objective_state(world, "push", PushObjectiveState)

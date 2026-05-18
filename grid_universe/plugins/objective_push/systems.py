from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.plugins.metadata.commands import (
    publish_world_state,
)
from grid_universe.plugins.objective_push.components import PushGoal
from grid_universe.plugins.objective_push.resources import PushObjectiveState
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.queries import entities_with_components_at
from grid_universe.plugins.push.components import Pushable
from grid_universe.plugins.terminal.intents import WinIntent


def evaluate_push_objective_system(world: World) -> None:
    if not world.resources.get(PushObjectiveState).enabled:
        return
    pushable_ids = set(world.components(Pushable))
    if pushable_ids and all(
        _is_at_push_goal(world, entity_id) for entity_id in pushable_ids
    ):
        world.intents.emit(WinIntent())


def _is_at_push_goal(world: World, entity_id: EntityID) -> bool:
    position = world.get(entity_id, Position)
    if position is None:
        return False
    return bool(entities_with_components_at(world, position, PushGoal))


def publish_state_system(world: World) -> None:
    if world.resources.get(PushObjectiveState).enabled:
        publish_world_state(world, "objective", "push")

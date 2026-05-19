from __future__ import annotations

from typing import Any

from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.gridstate.entity import BaseEntity, Entity
from grid_universe.gridstate.gridstate import (
    GridState,
    ObjectiveName,
    ObjectiveNames,
    Position,
)
from grid_universe.plugins.ai_greedy_chase.components import GreedyChase
from grid_universe.plugins.ai_path_chase.components import PathChase
from grid_universe.plugins.clock.resources import Clock
from grid_universe.plugins.inventory.components import Inventory
from grid_universe.plugins.movement.resources import ActiveMovementRule
from grid_universe.plugins.objective_collect.resources import CollectObjectiveState
from grid_universe.plugins.objective_exit.resources import ExitObjectiveState
from grid_universe.plugins.objective_push.resources import PushObjectiveState
from grid_universe.plugins.objective_unlock.resources import UnlockObjectiveState
from grid_universe.plugins.portal.components import Portal
from grid_universe.plugins.position.components import Position as PositionComp
from grid_universe.plugins.position.queries import build_position_index
from grid_universe.plugins.position.resources import GridConfig
from grid_universe.plugins.position.resources import (
    PositionIndex,
    PositionMotion,
    PositionSnapshot,
)
from grid_universe.plugins.score.resources import Score, StepCost
from grid_universe.plugins.effect.components import Status
from grid_universe.plugins.terminal.resources import TerminalState


EntityIDsByObject = dict[int, EntityID]


def _alloc_from_obj(
    obj: BaseEntity,
    world: World,
    entity_ids: EntityIDsByObject,
    place_pos: Position | None = None,
) -> EntityID:
    entity_id = entity_ids[id(obj)]
    world.reserve_entity(entity_id)
    for _, component in obj.iter_components():
        world.add_component(entity_id, component)
    if place_pos is not None:
        world.add_component(entity_id, PositionComp(*place_pos))
    return entity_id


def _add_resources(gridstate: GridState, world: World) -> None:
    world.resources.add(GridConfig(gridstate.width, gridstate.height, gridstate.seed))
    world.resources.add(ActiveMovementRule(gridstate.movement))
    _add_objective_resources(gridstate, world)
    world.resources.add(Score(gridstate.score))
    world.resources.add(StepCost(gridstate.step_cost))
    world.resources.add(Clock(gridstate.turn, gridstate.turn_limit))
    world.resources.add(TerminalState(gridstate.win, gridstate.lose, gridstate.message))


def _add_objective_resources(gridstate: GridState, world: World) -> None:
    set_objectives(world, gridstate.objectives)


def set_objectives(world: World, objectives: ObjectiveNames) -> None:
    objective_set = set(objectives)
    _set_collect_objective(world, "collect" in objective_set)
    _set_exit_objective(world, "exit" in objective_set)
    _set_unlock_objective(world, "unlock" in objective_set)
    _set_push_objective(world, "push" in objective_set)


def _set_collect_objective(world: World, enabled: bool) -> None:
    state = (
        world.resources.get(CollectObjectiveState)
        if world.resources.has(CollectObjectiveState)
        else CollectObjectiveState()
    )
    state.enabled = enabled
    state.satisfied = False
    state.collected_ids.clear()
    world.resources.set(CollectObjectiveState, state)


def _set_exit_objective(world: World, enabled: bool) -> None:
    state = (
        world.resources.get(ExitObjectiveState)
        if world.resources.has(ExitObjectiveState)
        else ExitObjectiveState()
    )
    state.enabled = enabled
    state.satisfied = False
    world.resources.set(ExitObjectiveState, state)


def _set_unlock_objective(world: World, enabled: bool) -> None:
    state = (
        world.resources.get(UnlockObjectiveState)
        if world.resources.has(UnlockObjectiveState)
        else UnlockObjectiveState()
    )
    state.enabled = enabled
    state.satisfied = False
    world.resources.set(UnlockObjectiveState, state)


def _set_push_objective(world: World, enabled: bool) -> None:
    state = (
        world.resources.get(PushObjectiveState)
        if world.resources.has(PushObjectiveState)
        else PushObjectiveState()
    )
    state.enabled = enabled
    state.satisfied = False
    world.resources.set(PushObjectiveState, state)


def _prepare_position_resources(world: World) -> None:
    if not world.resources.has(PositionIndex):
        world.resources.add(PositionIndex())
    if not world.resources.has(PositionSnapshot):
        world.resources.add(PositionSnapshot())
    if not world.resources.has(PositionMotion):
        world.resources.add(PositionMotion())
    world.resources.get(PositionIndex).index = build_position_index(
        world.components(PositionComp)
    )


def _grid_objects(gridstate: GridState) -> list[BaseEntity]:
    objects: dict[int, BaseEntity] = {}
    for x in range(gridstate.width):
        for y in range(gridstate.height):
            for obj in gridstate.grid[x][y]:
                _collect_materialized_objects(obj, objects)
    return list(objects.values())


def _collect_materialized_objects(
    obj: BaseEntity,
    objects: dict[int, BaseEntity],
) -> None:
    object_id = id(obj)
    if object_id in objects:
        return
    objects[object_id] = obj
    for _, nested_objects in obj.iter_nested_objects():
        for nested_obj in nested_objects:
            _collect_materialized_objects(nested_obj, objects)


def _assign_entity_ids(gridstate: GridState, world: World) -> EntityIDsByObject:
    entity_ids: EntityIDsByObject = {}
    explicit_ids: set[EntityID] = set()
    objects = _grid_objects(gridstate)

    for obj in objects:
        entity_id = obj.entity_id
        if entity_id is None:
            continue
        if entity_id in explicit_ids:
            raise ValueError(f"Duplicate EntityID {entity_id} detected")
        explicit_ids.add(entity_id)
        world.reserve_entity(entity_id)
        entity_ids[id(obj)] = entity_id

    for obj in objects:
        if id(obj) in entity_ids:
            continue
        entity_id = world.create_entity()
        obj.entity_id = entity_id
        entity_ids[id(obj)] = entity_id

    return entity_ids


def load_gridstate(world: World, gridstate: GridState) -> World:
    world.clear_transient_state()
    world.clear_content()
    _add_resources(gridstate, world)
    entity_ids = _assign_entity_ids(gridstate, world)
    obj_to_eid: dict[int, EntityID] = {}
    placed: list[tuple[BaseEntity, EntityID]] = []
    seen_ids: set[EntityID] = set()

    for x in range(gridstate.width):
        for y in range(gridstate.height):
            for obj in gridstate.grid[x][y]:
                entity_id = _alloc_from_obj(obj, world, entity_ids, place_pos=(x, y))
                if entity_id in seen_ids:
                    raise ValueError(f"Duplicate EntityID {entity_id} detected")
                seen_ids.add(entity_id)
                obj_to_eid[id(obj)] = entity_id
                placed.append((obj, entity_id))

                nested_lists = {
                    name: items for name, items in obj.iter_nested_objects()
                }
                if "inventory_list" in nested_lists:
                    inventory = world.get(entity_id, Inventory)
                    if inventory is None:
                        inventory = Inventory()
                        world.set_component(entity_id, Inventory, inventory)
                    item_ids = {
                        _alloc_from_obj(item, world, entity_ids)
                        for item in nested_lists["inventory_list"]
                    }
                    inventory.item_ids.update(item_ids)
                if "status_list" in nested_lists:
                    status = world.get(entity_id, Status) or Status(set())
                    effect_ids = {
                        _alloc_from_obj(effect, world, entity_ids)
                        for effect in nested_lists["status_list"]
                    }
                    world.set_component(
                        entity_id, Status, Status(status.effect_ids | effect_ids)
                    )

    for obj, entity_id in placed:
        greedy_target = getattr(obj, "greedy_chase_target_ref", None)
        if greedy_target is not None:
            target_id = obj_to_eid.get(id(greedy_target))
            if target_id is not None:
                world.set_component(
                    entity_id,
                    GreedyChase,
                    GreedyChase(target=target_id),
                )

        path_target = getattr(obj, "path_chase_target_ref", None)
        if path_target is not None:
            target_id = obj_to_eid.get(id(path_target))
            if target_id is not None:
                world.set_component(
                    entity_id,
                    PathChase,
                    PathChase(target=target_id),
                )

    for obj, entity_id in placed:
        mate_obj = getattr(obj, "portal_pair_ref", None)
        if mate_obj is None:
            continue
        mate_id = obj_to_eid.get(id(mate_obj))
        if mate_id is None:
            continue
        world.set_component(entity_id, Portal, Portal(pair_entity=mate_id))
        world.set_component(mate_id, Portal, Portal(pair_entity=entity_id))

    _prepare_position_resources(world)
    return world


def to_world(gridstate: GridState) -> World:
    return load_gridstate(World(), gridstate)


def _entity_object_from_world(world: World, entity_id: EntityID) -> Entity:
    kwargs: dict[str, Any] = {}
    for field_name, component_type in Entity.field_to_component().items():
        component = world.get(entity_id, component_type)
        if component is not None:
            kwargs[field_name] = component

    inventory = world.get(entity_id, Inventory)
    if inventory is not None:
        kwargs["inventory_list"] = [
            _entity_object_from_world(world, item_id) for item_id in inventory.item_ids
        ]
        kwargs["inventory"] = Inventory()
    else:
        kwargs["inventory_list"] = []

    status = world.get(entity_id, Status)
    if status is not None:
        kwargs["status_list"] = [
            _entity_object_from_world(world, effect_id)
            for effect_id in status.effect_ids
        ]
        kwargs["status"] = Status(set())
    else:
        kwargs["status_list"] = []

    return Entity(entity_id=entity_id, **kwargs)


def _restore_entity_references(
    world: World,
    entity_id: EntityID,
    entity: Entity,
    placed_objs: dict[EntityID, Entity],
) -> None:
    greedy_chase = world.get(entity_id, GreedyChase)
    if greedy_chase is not None and greedy_chase.target is not None:
        target = placed_objs.get(greedy_chase.target)
        if target is not None:
            entity.greedy_chase_target_ref = target
        entity.greedy_chase = GreedyChase()

    path_chase = world.get(entity_id, PathChase)
    if path_chase is not None and path_chase.target is not None:
        target = placed_objs.get(path_chase.target)
        if target is not None:
            entity.path_chase_target_ref = target
        entity.path_chase = PathChase()

    portal = world.get(entity_id, Portal)
    if portal is not None:
        mate = placed_objs.get(portal.pair_entity)
        if mate is not None:
            entity.portal_pair_ref = mate
            if mate.portal_pair_ref is None:
                mate.portal_pair_ref = entity
        entity.portal = Portal(pair_entity=-1)


def from_world(world: World) -> GridState:
    grid = world.resources.get(GridConfig)
    movement = world.resources.get(ActiveMovementRule)
    score = world.resources.get(Score)
    step_cost = world.resources.get(StepCost)
    clock = world.resources.get(Clock)
    terminal = world.resources.get(TerminalState)
    gridstate = GridState(
        width=grid.width,
        height=grid.height,
        movement=movement.name,
        objectives=objective_names(world),
        seed=grid.seed,
        step_cost=step_cost.amount,
        turn=clock.turn,
        score=score.value,
        turn_limit=clock.turn_limit,
        win=terminal.win,
        lose=terminal.lose,
        message=terminal.message,
    )
    placed_objs: dict[EntityID, Entity] = {}
    for entity_id, position in sorted(world.components(PositionComp).items()):
        if not (0 <= position.x < grid.width and 0 <= position.y < grid.height):
            continue
        obj = _entity_object_from_world(world, entity_id)
        placed_objs[entity_id] = obj
        gridstate.add((position.x, position.y), obj)
    for entity_id, obj in placed_objs.items():
        _restore_entity_references(world, entity_id, obj, placed_objs)
    return gridstate


def objective_names(world: World) -> ObjectiveNames:
    objectives: list[ObjectiveName] = []
    if (
        world.resources.has(CollectObjectiveState)
        and world.resources.get(CollectObjectiveState).enabled
    ):
        objectives.append("collect")
    if (
        world.resources.has(ExitObjectiveState)
        and world.resources.get(ExitObjectiveState).enabled
    ):
        objectives.append("exit")
    if (
        world.resources.has(UnlockObjectiveState)
        and world.resources.get(UnlockObjectiveState).enabled
    ):
        objectives.append("unlock")
    if (
        world.resources.has(PushObjectiveState)
        and world.resources.get(PushObjectiveState).enabled
    ):
        objectives.append("push")
    return tuple(objectives) or ("exit",)

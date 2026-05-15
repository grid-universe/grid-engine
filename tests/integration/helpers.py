from grid_universe.actions import Action
from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.grid.convert import to_world
from grid_universe.grid.entity import BaseEntity
from grid_universe.grid.gridstate import GridState
from grid_universe.plugins.damage.components import Health
from grid_universe.plugins.inventory.components import Inventory
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.score.resources import Score
from grid_universe.plugins.status.components import Status
from grid_universe.plugins.terminal.resources import TerminalState
from grid_universe.step import step


def grid(
    width: int = 5,
    height: int = 5,
    *,
    movement: str = "cardinal",
    objective: str = "exit",
    step_cost: int = 0,
    turn_limit: int | None = None,
) -> GridState:
    gridstate = GridState(
        width,
        height,
        movement=movement,
        objective=objective,
        step_cost=step_cost,
        turn_limit=turn_limit,
    )
    return gridstate


def entity_id(entity: BaseEntity) -> EntityID:
    assert entity.entity_id is not None
    return entity.entity_id


def world_from(gridstate: GridState) -> World:
    return to_world(gridstate)


def step_agent(world: World, agent: BaseEntity, action: Action) -> World:
    return step(world, action, agent_id=entity_id(agent))


def position_of(world: World, entity: BaseEntity) -> tuple[int, int] | None:
    position = world.get(entity_id(entity), Position)
    if position is None:
        return None
    return position.x, position.y


def health_of(world: World, entity: BaseEntity) -> int:
    health = world.get(entity_id(entity), Health)
    assert health is not None
    return health.current


def inventory_of(world: World, entity: BaseEntity) -> set[EntityID]:
    inventory = world.get(entity_id(entity), Inventory)
    assert inventory is not None
    return inventory.item_ids


def status_effects_of(world: World, entity: BaseEntity) -> set[EntityID]:
    status = world.get(entity_id(entity), Status)
    assert status is not None
    return status.effect_ids


def score_of(world: World) -> int:
    return world.resources.get(Score).value


def terminal_state(world: World) -> TerminalState:
    return world.resources.get(TerminalState)

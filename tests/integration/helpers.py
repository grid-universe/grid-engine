from grid_universe.env import Action, to_plugin_action
from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.plugins.agent.components import Agent
from grid_universe.plugins.agent.resources import AgentAction
from grid_universe.gridstate.convert import to_world
from grid_universe.gridstate.entity import BaseEntity
from grid_universe.gridstate.gridstate import GridState, ObjectiveNames
from grid_universe.plugins.damage.components import Health
from grid_universe.plugins.inventory.components import Inventory
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.score.resources import Score
from grid_universe.plugins.effect.components import Status
from grid_universe.plugins.terminal.resources import TerminalState
from grid_universe.presets.default import default_app_for_world


def grid(
    width: int = 5,
    height: int = 5,
    *,
    movement: str = "cardinal",
    objectives: ObjectiveNames = ("exit",),
    step_cost: int = 0,
    turn_limit: int | None = None,
) -> GridState:
    gridstate = GridState(
        width,
        height,
        movement=movement,
        objectives=objectives,
        step_cost=step_cost,
        turn_limit=turn_limit,
    )
    return gridstate


def entity_id(entity: BaseEntity) -> EntityID:
    assert entity.entity_id is not None
    return entity.entity_id


def world_from(gridstate: GridState) -> World:
    world = to_world(gridstate)
    default_app_for_world(world).reset(world)
    return world


def step_world(
    world: World,
    action: object,
    agent_id: EntityID | None = None,
    *,
    in_place: bool = False,
) -> World:
    if not in_place:
        world = world.clone()

    if agent_id is None:
        agent_id = next(iter(world.components(Agent)), None)
    if agent_id is None:
        raise ValueError("World contains no agent")

    world.resources.set(AgentAction, AgentAction(to_plugin_action(action), agent_id))
    default_app_for_world(world).step(world)
    return world


def step_agent(world: World, agent: BaseEntity, action: Action) -> World:
    return step_world(world, action, agent_id=entity_id(agent))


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

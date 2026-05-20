from grid_universe.env import Action, to_plugin_action
from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.builder import (
    MovementName,
    ObjectiveNames,
    WorldBuilder,
    default_app,
)
from grid_universe.plugins.agent.api import submit_agent_action
from grid_universe.plugins.agent.components import Agent
from grid_universe.plugins.damage.components import Health
from grid_universe.plugins.inventory.components import Inventory
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.score.resources import Score
from grid_universe.plugins.effect.components import Status
from grid_universe.plugins.terminal.resources import TerminalState


class RuntimeWorldBuilder:
    def __init__(
        self,
        builder: WorldBuilder,
        *,
        movement: MovementName,
        objectives: ObjectiveNames,
    ) -> None:
        self.builder = builder
        self.movement = movement
        self.objectives = objectives

    def __getattr__(self, name: str) -> object:
        return getattr(self.builder, name)

    def build(self) -> World:
        return self.builder.build()


RuntimeConfig = tuple[MovementName, ObjectiveNames]
_WORLD_RUNTIME: dict[int, RuntimeConfig] = {}


def grid(
    width: int = 5,
    height: int = 5,
    *,
    movement: MovementName = "cardinal",
    objectives: ObjectiveNames = ("exit",),
    step_cost: int = 0,
    turn_limit: int | None = None,
) -> RuntimeWorldBuilder:
    builder = WorldBuilder(width, height)
    if step_cost != 0:
        builder.with_step_cost(step_cost)
    if turn_limit is not None:
        builder.with_turn_limit(turn_limit)
    return RuntimeWorldBuilder(
        builder,
        movement=movement,
        objectives=objectives,
    )


def world_from(builder: RuntimeWorldBuilder) -> World:
    world = builder.build()
    config = (builder.movement, builder.objectives)
    default_app(*config).reset(world)
    _WORLD_RUNTIME[id(world)] = config
    return world


def step_world(
    world: World,
    action: object,
    agent_id: EntityID | None = None,
    *,
    in_place: bool = False,
) -> World:
    if not in_place:
        config = _WORLD_RUNTIME.get(id(world), ("cardinal", ("exit",)))
        world = world.clone()
        _WORLD_RUNTIME[id(world)] = config
    else:
        config = _WORLD_RUNTIME.get(id(world), ("cardinal", ("exit",)))

    if agent_id is None:
        agent_id = next(iter(world.components(Agent)), None)
    if agent_id is None:
        raise ValueError("World contains no agent")

    submit_agent_action(world, agent_id, to_plugin_action(action))
    default_app(*config).step(world)
    return world


def step_agent(world: World, agent_id: EntityID, action: Action) -> World:
    return step_world(world, action, agent_id=agent_id)


def position_of(world: World, entity_id: EntityID) -> tuple[int, int] | None:
    position = world.get(entity_id, Position)
    if position is None:
        return None
    return position.x, position.y


def health_of(world: World, entity_id: EntityID) -> int:
    health = world.get(entity_id, Health)
    assert health is not None
    return health.current


def inventory_of(world: World, entity_id: EntityID) -> set[EntityID]:
    inventory = world.get(entity_id, Inventory)
    assert inventory is not None
    return inventory.item_ids


def status_effects_of(world: World, entity_id: EntityID) -> set[EntityID]:
    status = world.get(entity_id, Status)
    assert status is not None
    return status.effect_ids


def score_of(world: World) -> int:
    return world.resources.get(Score).value


def terminal_state(world: World) -> TerminalState:
    return world.resources.get(TerminalState)

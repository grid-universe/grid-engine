from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.plugins.blocking.resources import OccupancyIndex
from grid_universe.plugins.blocking.systems import rebuild_occupancy_index_system
from grid_universe.plugins.clock.resources import Clock
from grid_universe.plugins.movement.resources import (
    MoveBlocks,
    MoveBudget,
    MoveBypasses,
    ActiveMovementRule,
)
from grid_universe.plugins.movement_cardinal.resources import CardinalMoveState
from grid_universe.plugins.movement_gravity.resources import GravityMoveState
from grid_universe.plugins.movement_mirror.resources import MirrorMoveState
from grid_universe.plugins.movement_slippery.resources import SlipperyMoveState
from grid_universe.plugins.movement_windy.resources import WindyMoveState
from grid_universe.plugins.movement_wraparound.resources import WraparoundMoveState
from grid_universe.plugins.ai_patrol.resources import PatrolMoveState
from grid_universe.plugins.damage.resources import DamageHitPairs, DamageMitigationPairs
from grid_universe.plugins.objective_collect.resources import CollectObjectiveState
from grid_universe.plugins.objective_collect_exit.resources import (
    CollectExitObjectiveState,
)
from grid_universe.plugins.objective_exit.resources import ExitObjectiveState
from grid_universe.plugins.objective_push.resources import PushObjectiveState
from grid_universe.plugins.objective_unlock.resources import UnlockObjectiveState
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.queries import build_position_index
from grid_universe.plugins.position.resources import (
    GridConfig,
    PositionDelta,
    PositionIndex,
    PositionMotion,
    PositionSnapshot,
)
from grid_universe.plugins.score.resources import Score, StepCost
from grid_universe.plugins.status.resources import (
    PreviousStatuses,
    StatusEffectUses,
)
from grid_universe.plugins.terminal.resources import TerminalState


def prepare_position_resources(world: World) -> None:
    if not world.resources.has(PositionIndex):
        world.resources.add(PositionIndex())
    if not world.resources.has(PositionSnapshot):
        world.resources.add(PositionSnapshot())
    if not world.resources.has(PositionMotion):
        world.resources.add(PositionMotion())
    world.resources.get(PositionIndex).index = build_position_index(
        world.components(Position)
    )
    if not world.resources.has(OccupancyIndex):
        world.resources.add(OccupancyIndex())
    rebuild_occupancy_index_system(world)


def make_world(
    *,
    width: int = 5,
    height: int = 5,
    movement: str = "cardinal",
    seed: int | None = None,
) -> World:
    world = World()
    world.resources.add(GridConfig(width=width, height=height, seed=seed))
    world.resources.add(ActiveMovementRule(name=movement))
    world.resources.add(MoveBudget())
    world.resources.add(MoveBlocks())
    world.resources.add(MoveBypasses())
    world.resources.add(CardinalMoveState())
    world.resources.add(MirrorMoveState())
    world.resources.add(WraparoundMoveState())
    world.resources.add(SlipperyMoveState())
    world.resources.add(GravityMoveState())
    world.resources.add(WindyMoveState())
    world.resources.add(PatrolMoveState())
    world.resources.add(DamageHitPairs())
    world.resources.add(DamageMitigationPairs())
    world.resources.add(ExitObjectiveState())
    world.resources.add(CollectObjectiveState())
    world.resources.add(CollectExitObjectiveState())
    world.resources.add(UnlockObjectiveState())
    world.resources.add(PushObjectiveState())
    world.resources.add(Clock())
    world.resources.add(Score())
    world.resources.add(StepCost())
    world.resources.add(PreviousStatuses())
    world.resources.add(StatusEffectUses())
    world.resources.add(TerminalState())
    world.resources.add(OccupancyIndex())
    prepare_position_resources(world)
    return world


def add_entity(
    world: World,
    position: Position | None = None,
    *components: object,
    entity_id: EntityID | None = None,
) -> EntityID:
    resolved_id = entity_id if entity_id is not None else world.create_entity()
    if position is not None:
        world.add_component(resolved_id, position)
    for component in components:
        world.add_component(resolved_id, component)
    prepare_position_resources(world)
    return resolved_id


def record_position_delta(
    world: World,
    entity_id: EntityID,
    from_position: Position,
    to_position: Position,
) -> None:
    motion = world.resources.get(PositionMotion)
    delta = PositionDelta(entity_id, from_position, to_position, (to_position,))
    motion.deltas.append(delta)
    motion.by_entity[entity_id] = delta
    motion.by_position.setdefault(to_position, set()).add(entity_id)
    motion.by_from_position.setdefault(from_position, set()).add(entity_id)
    motion.by_to_position.setdefault(to_position, set()).add(entity_id)

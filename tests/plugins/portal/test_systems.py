from grid_universe.plugins.blocking.components import Blocking
from grid_universe.plugins.overlap.components import Body
from grid_universe.plugins.overlap.systems import detect_overlap_system
from grid_universe.plugins.portal.components import Portal
from grid_universe.plugins.portal.systems import teleport_overlapping_entities_system
from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.resources import PositionHistory
from grid_universe.plugins.position.systems import apply_position_intents_system
from tests.plugins.helpers import add_entity, make_world


def test_teleport_overlapping_entities_system_teleports_body_entity_entering_portal_once() -> (
    None
):
    world = make_world(width=5, height=1)
    entity_id = add_entity(world, Position(1, 0), Body())
    portal_a = add_entity(world, Position(1, 0))
    portal_b = add_entity(world, Position(3, 0))
    world.add_component(portal_a, Portal(pair_entity=portal_b))
    world.add_component(portal_b, Portal(pair_entity=portal_a))
    world.resources.get(PositionHistory).previous = {
        entity_id: Position(0, 0),
        portal_a: Position(1, 0),
        portal_b: Position(3, 0),
    }

    detect_overlap_system(world)
    teleport_overlapping_entities_system(world)
    apply_position_intents_system(world)

    assert world.get(entity_id, Position) == Position(3, 0)


def test_teleport_overlapping_entities_system_does_not_teleport_entity_already_standing_on_portal() -> (
    None
):
    world = make_world(width=5, height=1)
    entity_id = add_entity(world, Position(1, 0), Body())
    portal_a = add_entity(world, Position(1, 0))
    portal_b = add_entity(world, Position(3, 0))
    world.add_component(portal_a, Portal(pair_entity=portal_b))
    world.add_component(portal_b, Portal(pair_entity=portal_a))
    world.resources.get(PositionHistory).previous = {
        entity_id: Position(1, 0),
        portal_a: Position(1, 0),
        portal_b: Position(3, 0),
    }

    detect_overlap_system(world)
    teleport_overlapping_entities_system(world)

    assert world.get(entity_id, Position) == Position(1, 0)


def test_teleport_overlapping_entities_system_does_not_teleport_when_pair_position_is_blocked() -> (
    None
):
    world = make_world(width=5, height=1)
    entity_id = add_entity(world, Position(1, 0), Body())
    portal_a = add_entity(world, Position(1, 0))
    portal_b = add_entity(world, Position(3, 0))
    add_entity(world, Position(3, 0), Blocking())
    world.add_component(portal_a, Portal(pair_entity=portal_b))
    world.add_component(portal_b, Portal(pair_entity=portal_a))
    world.resources.get(PositionHistory).previous = {entity_id: Position(0, 0)}

    detect_overlap_system(world)
    teleport_overlapping_entities_system(world)

    assert world.get(entity_id, Position) == Position(1, 0)


def test_teleport_overlapping_entities_system_ignores_missing_pair_position() -> None:
    world = make_world(width=5, height=1)
    entity_id = add_entity(world, Position(1, 0), Body())
    portal_id = add_entity(world, Position(1, 0), Portal(pair_entity=999))
    world.resources.get(PositionHistory).previous = {
        entity_id: Position(0, 0),
        portal_id: Position(1, 0),
    }

    detect_overlap_system(world)
    teleport_overlapping_entities_system(world)

    assert world.get(entity_id, Position) == Position(1, 0)


def test_teleport_overlapping_entities_system_blocks_swapping_occupied_portals() -> (
    None
):
    world = make_world(width=5, height=1)
    first_entity = add_entity(world, Position(1, 0), Body(), Blocking())
    second_entity = add_entity(world, Position(3, 0), Body(), Blocking())
    first_portal = add_entity(world, Position(1, 0), Portal(pair_entity=4))
    second_portal = add_entity(world, Position(3, 0), Portal(pair_entity=3))
    world.set_component(first_portal, Portal, Portal(pair_entity=second_portal))
    world.set_component(second_portal, Portal, Portal(pair_entity=first_portal))
    world.resources.get(PositionHistory).previous = {
        first_entity: Position(0, 0),
        second_entity: Position(4, 0),
        first_portal: Position(1, 0),
        second_portal: Position(3, 0),
    }

    detect_overlap_system(world)
    teleport_overlapping_entities_system(world)

    assert world.get(first_entity, Position) == Position(1, 0)
    assert world.get(second_entity, Position) == Position(3, 0)

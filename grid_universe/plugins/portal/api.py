from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.plugins.portal.components import Portal

UNPAIRED_PORTAL: EntityID = -1


def unpaired_portal() -> Portal:
    return Portal(pair_entity=UNPAIRED_PORTAL)


def link_portals(world: World, first_id: EntityID, second_id: EntityID) -> None:
    if world.get(first_id, Portal) is None:
        raise ValueError(f"Portal pair EntityID {first_id} is not a portal")
    if world.get(second_id, Portal) is None:
        raise ValueError(f"Portal pair EntityID {second_id} is not a portal")
    world.set_component(first_id, Portal, Portal(pair_entity=second_id))
    world.set_component(second_id, Portal, Portal(pair_entity=first_id))


__all__ = ["UNPAIRED_PORTAL", "link_portals", "unpaired_portal"]

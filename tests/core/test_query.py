from grid_universe.core.query import has_component_pair
from grid_universe.core.world import World


class First:
    pass


class Second:
    pass


def test_has_component_pair_accepts_either_order() -> None:
    world = World()
    first_id = world.create_entity()
    second_id = world.create_entity()
    world.add_component(first_id, First())
    world.add_component(second_id, Second())

    assert has_component_pair(world, first_id, second_id, First, Second)
    assert has_component_pair(world, first_id, second_id, Second, First)


def test_has_component_pair_rejects_missing_pair() -> None:
    world = World()
    first_id = world.create_entity()
    second_id = world.create_entity()
    world.add_component(first_id, First())

    assert not has_component_pair(world, first_id, second_id, First, Second)

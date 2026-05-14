from grid_universe.plugins.effect_immunity.components import Immunity
from grid_universe.plugins.status.components import TimeLimit, UsageLimit
from grid_universe.plugins.status.instances import spawn_status_effect
from tests.plugins.helpers import add_entity, make_world


def test_spawn_status_effect_copies_limit_components_from_source() -> None:
    world = make_world()
    source_id = add_entity(world, None, TimeLimit(2), UsageLimit(3))

    effect_id = spawn_status_effect(world, source_id, Immunity())

    assert effect_id != source_id
    assert world.get(effect_id, Immunity) == Immunity()
    assert world.get(effect_id, TimeLimit) == TimeLimit(2)
    assert world.get(effect_id, UsageLimit) == UsageLimit(3)

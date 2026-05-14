from grid_universe.plugins.position.components import Position
from grid_universe.plugins.position.intents import (
    RemovePositionIntent,
    SetPositionIntent,
)


def test_position_intents_store_entity_and_position_data() -> None:
    assert SetPositionIntent(1, Position(2, 3)) == SetPositionIntent(1, Position(2, 3))
    assert RemovePositionIntent(1) == RemovePositionIntent(1)

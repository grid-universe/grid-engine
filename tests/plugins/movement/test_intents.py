from grid_universe.plugins.movement.intents import (
    BlockMoveIntent,
    BypassMoveIntent,
    CancelMoveContinuationIntent,
    MoveIntent,
    OverrideMoveBudgetIntent,
)
from grid_universe.plugins.position.components import Position


def test_move_intent_defaults_to_not_requiring_agent() -> None:
    intent = MoveIntent(entity_id=1, to_position=Position(2, 3))

    assert intent.entity_id == 1
    assert intent.to_position == Position(2, 3)
    assert not intent.require_agent


def test_block_move_intent_targets_entity_position_pair() -> None:
    intent = BlockMoveIntent(entity_id=1, target_position=Position(2, 3))

    assert intent.entity_id == 1
    assert intent.target_position == Position(2, 3)


def test_bypass_move_intent_targets_entity() -> None:
    intent = BypassMoveIntent(entity_id=1)

    assert intent.entity_id == 1


def test_override_move_budget_intent_stores_value() -> None:
    assert OverrideMoveBudgetIntent(value=3).value == 3


def test_cancel_move_continuation_intent_is_value_object() -> None:
    assert CancelMoveContinuationIntent() == CancelMoveContinuationIntent()

from grid_universe.plugins.overlap.messages import EntityContacted, EntityOverlapped


def test_entity_overlapped_stores_pair_ids() -> None:
    message = EntityOverlapped(first_id=1, second_id=2)

    assert message.first_id == 1
    assert message.second_id == 2


def test_entity_contacted_stores_pair_ids() -> None:
    message = EntityContacted(first_id=1, second_id=2)

    assert message.first_id == 1
    assert message.second_id == 2

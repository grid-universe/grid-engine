from grid_universe.plugins.overlap.events import EntityContacted, EntityOverlapped


def test_entity_overlapped_stores_pair_ids() -> None:
    event = EntityOverlapped(first_id=1, second_id=2)

    assert event.first_id == 1
    assert event.second_id == 2


def test_entity_contacted_stores_pair_ids() -> None:
    event = EntityContacted(first_id=1, second_id=2)

    assert event.first_id == 1
    assert event.second_id == 2

from grid_universe.core.entity import EntityAllocator


def test_entity_allocator_creates_monotonic_ids() -> None:
    allocator = EntityAllocator()

    assert allocator.create() == 1
    assert allocator.create() == 2


def test_entity_allocator_reserve_only_moves_forward() -> None:
    allocator = EntityAllocator(next_id=3)

    allocator.reserve(10)
    assert allocator.create() == 11

    allocator.reserve(4)
    assert allocator.create() == 12

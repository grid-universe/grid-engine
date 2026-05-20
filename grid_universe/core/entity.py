from dataclasses import dataclass

EntityID = int


@dataclass
class EntityAllocator:
    next_id: EntityID = 1

    def create(self) -> EntityID:
        entity_id = self.next_id
        self.next_id += 1
        return entity_id

    def reserve(self, entity_id: EntityID) -> None:
        self.next_id = max(self.next_id, entity_id + 1)

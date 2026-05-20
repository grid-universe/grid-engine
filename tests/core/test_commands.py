from dataclasses import dataclass

from grid_universe.core.commands import Command
from grid_universe.core.world import World


@dataclass(frozen=True)
class FirstComponent:
    value: int


@dataclass(frozen=True)
class SecondComponent:
    value: str


@dataclass(frozen=True)
class AddSecondComponentCommand:
    entity_id: int

    def apply(self, world: World) -> None:
        world.commands.add_component(self.entity_id, SecondComponent("queued"))


def test_commands_spawn_entities_deferred_until_apply() -> None:
    world = World()

    entity_id = world.commands.spawn(FirstComponent(1))

    assert entity_id not in world.entities
    assert world.get(entity_id, FirstComponent) is None

    world.commands.apply()

    assert entity_id in world.entities
    assert world.get(entity_id, FirstComponent) == FirstComponent(1)


def test_commands_despawn_entities_deferred_until_apply() -> None:
    world = World()
    entity_id = world.create_entity()
    world.add_component(entity_id, FirstComponent(1))

    world.commands.despawn(entity_id)

    assert entity_id in world.entities
    assert world.get(entity_id, FirstComponent) == FirstComponent(1)

    world.commands.apply()

    assert entity_id not in world.entities
    assert world.get(entity_id, FirstComponent) is None


def test_commands_update_components_deferred_until_apply() -> None:
    world = World()
    entity_id = world.create_entity()
    world.add_component(entity_id, FirstComponent(1))

    world.commands.remove_component(entity_id, FirstComponent)
    world.commands.add_component(entity_id, SecondComponent("added"))

    assert world.get(entity_id, FirstComponent) == FirstComponent(1)
    assert world.get(entity_id, SecondComponent) is None

    world.commands.apply()

    assert world.get(entity_id, FirstComponent) is None
    assert world.get(entity_id, SecondComponent) == SecondComponent("added")


def test_commands_apply_commands_queued_by_commands() -> None:
    world = World()
    entity_id = world.create_entity()
    command: Command = AddSecondComponentCommand(entity_id)

    world.commands.queue(command)
    world.commands.apply()

    assert world.get(entity_id, SecondComponent) == SecondComponent("queued")


def test_commands_clear_discards_pending_commands() -> None:
    world = World()
    entity_id = world.commands.spawn(FirstComponent(1))

    world.commands.clear()
    world.commands.apply()

    assert entity_id not in world.entities
    assert world.get(entity_id, FirstComponent) is None

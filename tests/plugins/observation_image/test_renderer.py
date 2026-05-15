from grid_universe.examples.gameplay_levels import build_level_basic_movement
from grid_universe.plugins.appearance.components import Appearance, DirectionIndicator
from grid_universe.plugins.metadata.commands import add_tag, set_group
from grid_universe.plugins.metadata.components import Tags
from grid_universe.plugins.observation_image.renderer import (
    ImageRenderer,
    get_visible_groups,
    get_object_renderings,
)
from grid_universe.plugins.position.components import Position


def test_image_renderer_renders_state() -> None:
    state = build_level_basic_movement()

    image = ImageRenderer(resolution=64).render(state)

    assert image.mode == "RGBA"
    assert image.size == (64, 45)


def test_metadata_tags_drive_object_properties() -> None:
    world = build_level_basic_movement()
    entity_id = world.create_entity()
    world.add_component(entity_id, Position(0, 0))
    world.add_component(entity_id, Appearance(name="door"))

    assert world.get(entity_id, Tags) is None

    add_tag(world, entity_id, "locked")

    rendering = get_object_renderings(world, [entity_id], {})[0]

    assert rendering.properties == ("locked",)


def test_visible_groups_recolor_only_when_category_has_multiple_values() -> None:
    world = build_level_basic_movement()
    first_id = world.create_entity()
    second_id = world.create_entity()
    third_id = world.create_entity()

    set_group(world, first_id, "key", "blue")
    set_group(world, second_id, "key", "red")
    set_group(world, third_id, "portal", "1-2")

    groups = get_visible_groups(world)

    assert groups[first_id] == "key:blue"
    assert groups[second_id] == "key:red"
    assert groups[third_id] is None


def test_object_rendering_uses_appearance_direction_indicator() -> None:
    world = build_level_basic_movement()
    entity_id = world.create_entity()
    world.add_component(entity_id, Position(0, 0))
    world.add_component(entity_id, Appearance(name="monster"))
    world.add_component(entity_id, DirectionIndicator(direction=(0, 1), count=2))

    rendering = get_object_renderings(
        world,
        [entity_id],
        groups={entity_id: None},
    )[0]

    assert rendering.move_dir == (0, 1)
    assert rendering.move_speed == 2

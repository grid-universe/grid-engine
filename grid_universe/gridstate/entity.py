from __future__ import annotations

from collections.abc import Iterator, Mapping
from dataclasses import dataclass, field
from typing import Any, Final, cast

from grid_universe.core.entity import EntityID
from grid_universe.plugins.agent.components import Agent
from grid_universe.plugins.ai_greedy_chase.components import GreedyChase
from grid_universe.plugins.ai_patrol.components import Patrol
from grid_universe.plugins.ai_path_chase.components import PathChase
from grid_universe.plugins.appearance.components import Appearance
from grid_universe.plugins.blocking.components import Blocking
from grid_universe.plugins.damage.components import Damage, Health, LethalDamage
from grid_universe.plugins.doorkey.components import Key, Locked
from grid_universe.plugins.effect_immunity.components import GrantsImmunity, Immunity
from grid_universe.plugins.effect_phasing.components import GrantsPhasing, Phasing
from grid_universe.plugins.effect_speed_boost.components import (
    GrantsSpeedBoost,
    SpeedBoost,
)
from grid_universe.plugins.inventory.components import Inventory, InventoryItem
from grid_universe.plugins.objective_collect.components import Required
from grid_universe.plugins.objective_exit.components import Exit
from grid_universe.plugins.objective_push.components import PushGoal
from grid_universe.plugins.overlap.components import Body
from grid_universe.plugins.pickup.components import Collectible
from grid_universe.plugins.portal.components import Portal
from grid_universe.plugins.push.components import Pushable
from grid_universe.plugins.score.components import Cost, Reward
from grid_universe.plugins.effect.components import Status, TimeLimit, UsageLimit

# ---- Registries ----

ComponentType = type[Any]
FieldName = str

FIELD_TO_COMPONENT: Final[Mapping[FieldName, ComponentType]] = {
    # Properties
    "agent": Agent,
    "appearance": Appearance,
    "blocking": Blocking,
    "collectible": Collectible,
    "body": Body,
    "cost": Cost,
    "damage": Damage,
    "exit": Exit,
    "health": Health,
    "inventory": Inventory,
    "inventory_item": InventoryItem,
    "key": Key,
    "lethal_damage": LethalDamage,
    "locked": Locked,
    "greedy_chase": GreedyChase,
    "patrol": Patrol,
    "path_chase": PathChase,
    "portal": Portal,
    "pushable": Pushable,
    "push_goal": PushGoal,
    "required": Required,
    "reward": Reward,
    "status": Status,
    # Powerups are pickup entities; effects are active status entities.
    "grants_immunity": GrantsImmunity,
    "grants_phasing": GrantsPhasing,
    "grants_speed_boost": GrantsSpeedBoost,
    "immunity": Immunity,
    "phasing": Phasing,
    "speed_boost": SpeedBoost,
    "time_limit": TimeLimit,
    "usage_limit": UsageLimit,
}

REFERENCE_FIELD_TO_COMPONENT: Final[Mapping[FieldName, ComponentType]] = {
    "greedy_chase_target_ref": GreedyChase,
    "path_chase_target_ref": PathChase,
    "portal_pair_ref": Portal,
}

# Grid representation nested lists (contain BaseEntity instances); tuple avoids forward-ref type mismatch
NESTED_FIELDS: Final[tuple[FieldName, ...]] = ("inventory_list", "status_list")


def _empty_objs() -> list["BaseEntity"]:
    return []


# ---- Base classes ----


@dataclass
class BaseEntity:
    """
    Minimal base for grid state entities.
    """

    entity_id: EntityID | None = None

    def __post_init__(self) -> None:
        validate_entity(self)

    def iter_components(self) -> Iterator[tuple[FieldName, Any]]:
        """Yield (store_name, component) for non-None ECS/effect components present on this object."""
        for name in FIELD_TO_COMPONENT.keys():
            if hasattr(self, name):
                value = getattr(self, name)
                if value is not None:
                    yield name, value

    def iter_nested_objects(self) -> Iterator[tuple[FieldName, list["BaseEntity"]]]:
        """Yield (store_name, list[BaseEntity]) for non-empty nested lists."""
        for name in NESTED_FIELDS:
            if hasattr(self, name):
                lst_any = getattr(self, name, [])
                if lst_any:
                    # Cast for type checker; runtime checks are done in validate_entity
                    lst = cast(list[BaseEntity], lst_any)
                    yield name, list(lst)

    def iter_reference_fields(self) -> Iterator[tuple[FieldName, Any]]:
        """Yield (store_name, ref) for non-None cross-entity references."""
        for name in REFERENCE_FIELD_TO_COMPONENT.keys():
            if hasattr(self, name):
                ref = getattr(self, name)
                if ref is not None:
                    yield name, ref

    def __repr__(self) -> str:
        parts: list[str] = []
        for k, v in self.iter_components():
            parts.append(f"{k}={v!r}")
        for k, v in self.iter_nested_objects():
            parts.append(f"{k}=[{', '.join(type(x).__name__ for x in v)}]")
        for k, v in self.iter_reference_fields():
            parts.append(f"{k}={v!r}")
        return f"{type(self).__name__}({', '.join(parts)})"


@dataclass(repr=False)
class Entity(BaseEntity):
    """
    Generic entity with optional components, nested objects, and references.

    Games may subclass BaseEntity directly for tighter types, while this generic Entity
    remains a flexible builder-friendly shape.
    """

    # Components (optional)
    agent: Agent | None = None
    appearance: Appearance | None = None
    blocking: Blocking | None = None
    collectible: Collectible | None = None
    body: Body | None = None
    cost: Cost | None = None
    damage: Damage | None = None
    exit: Exit | None = None
    health: Health | None = None
    inventory: Inventory | None = None
    inventory_item: InventoryItem | None = None
    key: Key | None = None
    lethal_damage: LethalDamage | None = None
    locked: Locked | None = None
    greedy_chase: GreedyChase | None = None
    patrol: Patrol | None = None
    path_chase: PathChase | None = None
    portal: Portal | None = None
    pushable: Pushable | None = None
    push_goal: PushGoal | None = None
    required: Required | None = None
    reward: Reward | None = None
    status: Status | None = None

    # Powerups and active effects (optional)
    grants_immunity: GrantsImmunity | None = None
    grants_phasing: GrantsPhasing | None = None
    grants_speed_boost: GrantsSpeedBoost | None = None
    immunity: Immunity | None = None
    phasing: Phasing | None = None
    speed_boost: SpeedBoost | None = None
    time_limit: TimeLimit | None = None
    usage_limit: UsageLimit | None = None

    # Grid representation nested objects (not placed on the grid; materialized during conversion)
    inventory_list: list[BaseEntity] = field(default_factory=_empty_objs)
    status_list: list[BaseEntity] = field(default_factory=_empty_objs)

    # Grid representation reference fields (resolved during conversion)
    greedy_chase_target_ref: BaseEntity | None = None
    path_chase_target_ref: BaseEntity | None = None
    portal_pair_ref: BaseEntity | None = None

    @staticmethod
    def field_to_component() -> Mapping[FieldName, ComponentType]:
        return FIELD_TO_COMPONENT


# ---- Validation helper ----


def validate_entity(obj: BaseEntity) -> None:
    """
    Validate component, nested-list, and reference field types.
    """
    if obj.entity_id is not None and not isinstance(obj.entity_id, int):
        raise TypeError(
            f"Invalid type for 'entity_id': expected int, got {type(obj.entity_id).__name__}"
        )

    # Components/effects
    for name, comp_type in FIELD_TO_COMPONENT.items():
        if hasattr(obj, name):
            val = getattr(obj, name)
            if val is not None and not isinstance(val, comp_type):
                raise TypeError(
                    f"Invalid type for '{name}': expected {comp_type.__name__}, got {type(val).__name__}"
                )

    # Nested lists: must be lists of BaseEntity
    for list_name in NESTED_FIELDS:
        if hasattr(obj, list_name):
            lst_any: Any = getattr(obj, list_name, [])
            if not isinstance(lst_any, list):
                raise TypeError(
                    f"Invalid type for '{list_name}': expected list, got {type(lst_any).__name__}"
                )
            for item in lst_any:
                if not isinstance(item, BaseEntity):
                    raise TypeError(
                        f"Invalid nested item in '{list_name}': expected BaseEntity, got {type(item).__name__}"
                    )

    # References: BaseEntity refs
    for ref_name in (
        "greedy_chase_target_ref",
        "path_chase_target_ref",
        "portal_pair_ref",
    ):
        if hasattr(obj, ref_name):
            ref = getattr(obj, ref_name)
            if ref is not None and not isinstance(ref, BaseEntity):
                raise TypeError(
                    f"Invalid type for '{ref_name}': expected BaseEntity, got {type(ref).__name__}"
                )


# ---- Copy utility ----


def copy_entity_components(
    src: BaseEntity,
    dst: BaseEntity,
    include_nested: bool = True,
    include_refs: bool = True,
    preserve_entity_id: bool = False,
) -> BaseEntity:
    """
    Copy present fields from src to dst:

      - Components/effects: all keys in FIELD_TO_COMPONENT are copied when present on both src and dst.
      - Nested lists: fields in NESTED_FIELDS (shallow copies) when include_nested=True and present.
      - References: fields in REFERENCE_FIELD_TO_COMPONENT when include_refs=True and present.

    Args:
      src: Source entity.
      dst: Destination entity.
      include_nested: Whether to copy nested lists.
      include_refs: Whether to copy reference fields.
      preserve_entity_id: Whether to copy the entity_id from src to dst.

    Returns:
      dst (for chaining).
    """
    # Entity ID
    if preserve_entity_id:
        dst.entity_id = src.entity_id

    # Components/effects
    for name in FIELD_TO_COMPONENT.keys():
        if hasattr(src, name) and hasattr(dst, name):
            val = getattr(src, name)
            if val is not None:
                setattr(dst, name, val)

    # Nested lists
    if include_nested:
        for list_name in NESTED_FIELDS:
            if hasattr(src, list_name) and hasattr(dst, list_name):
                lst_any = getattr(src, list_name, [])
                if lst_any:
                    lst = cast(list[BaseEntity], lst_any)
                    setattr(dst, list_name, list(lst))

    # References
    if include_refs:
        for ref_name in REFERENCE_FIELD_TO_COMPONENT.keys():
            if hasattr(src, ref_name) and hasattr(dst, ref_name):
                setattr(dst, ref_name, getattr(src, ref_name, None))

    return dst

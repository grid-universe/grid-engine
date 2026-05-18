"""Convenience factory functions for building ``Entity`` objects.

Each helper returns a preconfigured `Entity` with a common pattern
(agent, wall, coin, key, door, portal, hazards, effects, etc.). These
are blueprints that can be converted into an ECS `grid_universe.core.world.World`
via `grid_universe.gridstate.convert.to_world`.
"""

from __future__ import annotations

from grid_universe.plugins.agent.components import Agent
from grid_universe.plugins.ai_greedy_chase.components import GreedyChase
from grid_universe.plugins.ai_patrol.components import Patrol
from grid_universe.plugins.ai_path_chase.components import PathChase
from grid_universe.plugins.appearance.components import Appearance
from grid_universe.plugins.blocking.components import Blocking
from grid_universe.plugins.damage.components import Damage, Health, LethalDamage
from grid_universe.plugins.doorkey.components import Key, Locked
from grid_universe.plugins.effect_immunity.components import GrantsImmunity
from grid_universe.plugins.effect_phasing.components import GrantsPhasing
from grid_universe.plugins.effect_speed_boost.components import GrantsSpeedBoost
from grid_universe.plugins.inventory.components import Inventory, InventoryItem
from grid_universe.plugins.movement.actions import Direction
from grid_universe.plugins.objective_collect.components import Required
from grid_universe.plugins.objective_exit.components import Exit
from grid_universe.plugins.objective_push.components import PushGoal
from grid_universe.plugins.overlap.components import Body
from grid_universe.plugins.pickup.components import Collectible
from grid_universe.plugins.portal.components import Portal
from grid_universe.plugins.push.components import Pushable
from grid_universe.plugins.score.components import Reward
from grid_universe.plugins.effect.components import Status, TimeLimit, UsageLimit
from .entity import Entity


def create_agent(health: int = 5) -> Entity:
    """Player-controlled agent with health + inventory + empty status."""
    return Entity(
        agent=Agent(),
        appearance=Appearance(name="human", priority=0),
        health=Health(current=health, max=health),
        body=Body(),
        inventory=Inventory(set()),
        status=Status(set()),
    )


def create_wall() -> Entity:
    """Blocking wall tile."""
    return Entity(
        appearance=Appearance(name="wall", background=True, priority=9),
        blocking=Blocking(),
    )


def create_exit() -> Entity:
    """Exit tile used in objectives."""
    return Entity(
        appearance=Appearance(name="exit", priority=9),
        exit=Exit(),
    )


def create_push_goal() -> Entity:
    """Goal tile for push objectives."""
    return Entity(
        appearance=Appearance(name="exit", priority=9),
        push_goal=PushGoal(),
    )


def create_coin(reward: int | None = None) -> Entity:
    """Collectible coin awarding optional score when picked up."""
    return Entity(
        appearance=Appearance(name="coin", icon=True, priority=4),
        collectible=Collectible(),
        inventory_item=InventoryItem(),
        reward=None if reward is None else Reward(amount=reward),
    )


def create_core(reward: int | None = None, required: bool = True) -> Entity:
    """Key objective collectible ("core") optionally giving reward."""
    return Entity(
        appearance=Appearance(name="core", icon=True, priority=4),
        collectible=Collectible(),
        inventory_item=InventoryItem(),
        reward=None if reward is None else Reward(amount=reward),
        required=Required() if required else None,
    )


def create_key(key_id: str) -> Entity:
    """Key item unlocking doors with matching ``key_id``."""
    return Entity(
        appearance=Appearance(name="key", icon=True, priority=4),
        collectible=Collectible(),
        inventory_item=InventoryItem(),
        key=Key(key_id=key_id),
    )


def create_door(key_id: str) -> Entity:
    """Locked door requiring a key with the same id."""
    return Entity(
        appearance=Appearance(name="door", priority=6),
        blocking=Blocking(),
        locked=Locked(key_id=key_id),
    )


def create_portal(*, pair: Entity | None = None) -> Entity:
    """Portal endpoint (optionally auto-paired by reference).

    If ``pair`` is provided we set reciprocal refs so conversion wires the
    pair entities with each other's id.
    """
    obj = Entity(
        appearance=Appearance(name="portal", priority=7),
        portal=Portal(pair_entity=-1),
    )
    if pair is not None:
        obj.portal_pair_ref = pair
        if pair.portal_pair_ref is None:
            pair.portal_pair_ref = obj
    return obj


def create_box(
    pushable: bool = True,
    patrol_direction: Direction | None = None,
    patrol_speed: int = 1,
) -> Entity:
    """Pushable / blocking box (optionally not pushable)."""
    return Entity(
        appearance=Appearance(name="box", priority=2),
        blocking=Blocking(),
        body=Body(),
        pushable=Pushable() if pushable else None,
        patrol=None
        if patrol_direction is None
        else Patrol(direction=patrol_direction, speed=patrol_speed),
    )


def create_monster(
    damage: int = 3,
    lethal: bool = False,
    *,
    patrol_direction: Direction | None = None,
    patrol_speed: int = 1,
    greedy_chase_target: Entity | None = None,
    path_chase_target: Entity | None = None,
) -> Entity:
    """Basic enemy with damage and optional autonomous AI behavior."""
    obj = Entity(
        appearance=Appearance(name="monster", priority=1),
        body=Body(),
        damage=Damage(amount=damage),
        lethal_damage=LethalDamage() if lethal else None,
        patrol=None
        if patrol_direction is None
        else Patrol(direction=patrol_direction, speed=patrol_speed),
        greedy_chase=GreedyChase() if greedy_chase_target is not None else None,
        path_chase=PathChase() if path_chase_target is not None else None,
    )
    if greedy_chase_target is not None:
        obj.greedy_chase_target_ref = greedy_chase_target
    if path_chase_target is not None:
        obj.path_chase_target_ref = path_chase_target
    return obj


def create_hazard(
    appearance: str,
    damage: int,
    lethal: bool = False,
    priority: int = 7,
) -> Entity:
    """Static damaging (optionally lethal) tile-like hazard."""
    return Entity(
        appearance=Appearance(name=appearance, priority=priority),
        body=Body(),
        damage=Damage(amount=damage),
        lethal_damage=LethalDamage() if lethal else None,
    )


def create_speed_boost_effect(
    move_budget: int,
    time: int | None = None,
    usage: int | None = None,
) -> Entity:
    """Collectible speed effect (optional time / usage limits)."""
    return Entity(
        appearance=Appearance(name="boots", icon=True, priority=4),
        collectible=Collectible(),
        grants_speed_boost=GrantsSpeedBoost(move_budget=move_budget),
        time_limit=TimeLimit(amount=time) if time is not None else None,
        usage_limit=UsageLimit(amount=usage) if usage is not None else None,
    )


def create_immunity_effect(
    time: int | None = None,
    usage: int | None = None,
) -> Entity:
    """Collectible immunity effect (optional limits)."""
    return Entity(
        appearance=Appearance(name="shield", icon=True, priority=4),
        collectible=Collectible(),
        grants_immunity=GrantsImmunity(),
        time_limit=TimeLimit(amount=time) if time is not None else None,
        usage_limit=UsageLimit(amount=usage) if usage is not None else None,
    )


def create_phasing_effect(
    time: int | None = None,
    usage: int | None = None,
) -> Entity:
    """Collectible phasing effect (optional limits)."""
    return Entity(
        appearance=Appearance(name="ghost", icon=True, priority=4),
        collectible=Collectible(),
        grants_phasing=GrantsPhasing(),
        time_limit=TimeLimit(amount=time) if time is not None else None,
        usage_limit=UsageLimit(amount=usage) if usage is not None else None,
    )

from __future__ import annotations

from grid_universe.core.world import World
from grid_universe.builder import WorldBuilder

# -------------------------
# World-wide constants
# -------------------------

TILE_COST = 3
COIN_REWARD = 5
CORE_REWARD = 0

# -------------------------
# Entity constants
# -------------------------

# Damage
HAZARD_DAMAGE = 2
ENEMY_DAMAGE = 1

# Agent default
AGENT_HEALTH = 5

# Powerups
SPEED_MULTIPLIER = 2
SPEED_TIME = 5
PHASE_TIME = 5
SHIELD_USAGE = 5

# -------------------------
# Constants
# -------------------------
TURN_LIMIT = 50


def _builder(width: int, height: int, seed: int) -> WorldBuilder:
    return (
        WorldBuilder(width, height)
        .with_seed(seed)
        .with_turn_limit(TURN_LIMIT)
        .with_step_cost(TILE_COST)
    )


def _border(builder: WorldBuilder) -> None:
    """Draw wall border (background walls)."""
    for x in range(builder.width):
        builder.add_wall((x, 0))
        builder.add_wall((x, builder.height - 1))
    for y in range(builder.height):
        builder.add_wall((0, y))
        builder.add_wall((builder.width - 1, y))


# -------------------------
# Worlds L0..L9 (mechanic ramp-up)
# -------------------------


def build_basic_movement(seed: int = 100) -> World:
    """L0: Movement smoke test (Exit).

    Args:
        seed (int): Deterministic seed stored on resulting ``World`` (used by rendering / RNG subsystems).

    Returns:
        World: Sample world.
    """
    w, h = 7, 5
    builder = _builder(w, h, seed)
    builder.add_agent((1, h // 2), health=5)
    builder.add_exit((w - 2, h // 2))
    # corridor wall
    for y in range(h):
        if y != h // 2:
            builder.add_wall((w // 2, y))
    return builder.build()


def build_maze_turns(seed: int = 101) -> World:
    """L1: Basic maze turns (Exit).

    Args:
        seed (int): Deterministic seed stored on resulting ``World``.

    Returns:
        World: Sample world.
    """
    w, h = 9, 7
    builder = _builder(w, h, seed)
    _border(builder)
    for x in range(2, w - 2):
        builder.add_wall((x, 2))
    for x in range(2, w - 2):
        if x != w // 2:
            builder.add_wall((x, h - 3))
    builder.add_agent((1, 1), health=5)
    builder.add_exit((w - 2, h - 2))
    return builder.build()


def build_optional_coin(seed: int = 102) -> World:
    """L2: Optional coin path (Exit).

    Coin reduce net cost along that route encouraging detour.

    Args:
        seed (int): Deterministic seed stored on resulting ``World``.

    Returns:
        World: Sample world.
    """
    w, h = 9, 7
    builder = _builder(w, h, seed)
    _border(builder)
    builder.add_wall((1, 2))
    builder.add_wall((3, 3))
    for x in range(3, w - 2):
        builder.add_wall((x, 2))
    for x in range(2, w - 2):
        if x != w // 2:
            builder.add_wall((x, h - 3))
    builder.add_agent((1, 1), health=5)
    builder.add_exit((w - 2, h - 2))
    for x in range(1, w - 2, 1):
        builder.add_coin((x, h - 2), reward=COIN_REWARD)
    return builder.build()


def build_required_one(seed: int = 103) -> World:
    """L3: One required core (Collect-then-Exit).

    Args:
        seed (int): Deterministic seed stored on resulting ``World``.

    Returns:
        World: Sample world.
    """
    w, h = 9, 7
    builder = _builder(w, h, seed)
    _border(builder)
    for y in range(1, h - 1):
        if y != h // 2:
            builder.add_wall((w // 2, y))
    builder.add_agent((1, h // 2), health=5)
    builder.add_exit((w - 2, h // 2))
    builder.add_core((w // 2 - 1, h // 2 - 1), reward=CORE_REWARD, required=True)
    return builder.build()


def build_required_two(seed: int = 104) -> World:
    """L4: Two required cores and backtracking (Collect-then-Exit).

    Args:
        seed (int): Deterministic seed stored on resulting ``World``.

    Returns:
        World: Sample world.
    """
    w, h = 11, 9
    builder = _builder(w, h, seed)
    _border(builder)
    midx, midy = w // 2, h // 2
    for x in range(1, w - 1):
        for y in range(1, h - 1):
            if x != midx and y != midy:
                builder.add_wall((x, y))
    builder.add_agent((1, midy), health=6)
    builder.add_exit((w - 2, midy))
    builder.add_core((midx, 1), reward=CORE_REWARD, required=True)  # reward=0
    builder.add_core((midx, h - 2), reward=CORE_REWARD, required=True)  # reward=0
    return builder.build()


def build_key_door(seed: int = 105) -> World:
    """L5: Key–Door gating (Exit).

    Args:
        seed (int): Deterministic seed stored on resulting ``World``.

    Returns:
        World: Sample world.
    """
    w, h = 11, 9
    builder = _builder(w, h, seed)
    for y in range(h):
        if y != h // 2:
            builder.add_wall((w // 2, y))
    builder.add_agent((1, h // 2), health=5)
    builder.add_exit((w - 2, h // 2))
    builder.add_key((2, h // 2 - 1), key_id="alpha")
    builder.add_door((w // 2, h // 2), key_id="alpha")
    return builder.build()


def build_hazard_detour(seed: int = 106) -> World:
    """L6: Hazard detour (damage=2) (Exit).

    Hazard imposes only base step cost but reduces health on contact.

    Args:
        seed (int): Deterministic seed stored on resulting ``World``.

    Returns:
        World: Sample world.
    """
    w, h = 11, 9
    builder = _builder(w, h, seed)
    builder.add_agent((1, h // 2), health=6)
    builder.add_exit((w - 2, h // 2))
    # Central hazard (2 dmg); side wall encourages detour, but cost remains uniform except coin tiles
    builder.add_hazard(
        (w // 2 - 1, h // 2),
        "spike",
        damage=HAZARD_DAMAGE,
        lethal=False,
    )
    for y in range(1, h - 1):
        if y != h // 2:
            builder.add_wall((w // 2 - 1, y))
    return builder.build()


def build_portal_shortcut(seed: int = 107) -> World:
    """L7: Portal pair shortcut (Exit).

    Args:
        seed (int): Deterministic seed stored on resulting ``World``.

    Returns:
        World: Sample world.
    """
    w, h = 11, 9
    builder = _builder(w, h, seed)
    builder.add_agent((1, h // 2), health=5)
    builder.add_exit((w - 2, h // 2))
    p1 = builder.add_portal((2, 1)).last_entity_id
    builder.add_portal((w - 1, h // 2), pair=p1)
    for x in range(3, w - 3):
        builder.add_wall((x, h // 2 - 1))
    return builder.build()


def build_pushable_box(seed: int = 108) -> World:
    """L8: Pushable box in narrow corridor (Exit).

    Args:
        seed (int): Deterministic seed stored on resulting ``World``.

    Returns:
        World: Sample world.
    """
    w, h = 11, 9
    builder = _builder(w, h, seed)
    for y in range(h):
        if y != h // 2:
            builder.add_wall((w // 2, y))
    builder.add_agent((1, h // 2), health=5)
    builder.add_exit((w - 2, h // 2))
    builder.add_box((w // 2 - 1, h // 2), pushable=True)
    return builder.build()


def build_enemy_patrol(seed: int = 109) -> World:
    """L9: Enemy patrol (damage=1) with safe avoidance (Exit).

    Args:
        seed (int): Deterministic seed stored on resulting ``World``.

    Returns:
        World: Sample world.
    """
    w, h = 13, 9
    builder = _builder(w, h, seed)
    builder.add_agent((2, h // 2), health=1)
    builder.add_exit((w - 2, h // 2))
    for y in range(h):
        if y not in [h // 2, h // 2 + 1]:
            builder.add_wall((w // 2, y))
            builder.add_wall((w // 2 + 1, y))
    builder.add_monster(
        (w // 2, h // 2),
        damage=ENEMY_DAMAGE,
        lethal=False,
        patrol_direction="down",
        patrol_speed=1,
    )
    builder.add_monster(
        (w // 2 + 1, h // 2),
        damage=ENEMY_DAMAGE,
        lethal=False,
        patrol_direction="down",
        patrol_speed=1,
    )
    return builder.build()


# -------------------------
# Power-ups introduced one-by-one (useful)
# -------------------------


def build_power_shield(seed: int = 110) -> World:
    """L10: Shield (Immunity 5 uses) — necessary at a choke.

    Unavoidable hazard (2 dmg) in a 1-wide corridor; agent has 2 HP. Without the
    shield effect the hazard would be lethal.

    Args:
        seed (int): Deterministic seed stored on resulting ``World``.

    Returns:
        World: Sample world.
    """
    w, h = 11, 9
    builder = _builder(w, h, seed)
    builder.add_agent((1, h // 2), health=2)
    builder.add_exit((w - 2, h // 2))
    for y in range(h):
        if y != h // 2:
            builder.add_wall((w // 2, y))
    builder.add_immunity((2, h // 2 - 3), usage=5)  # Shield
    builder.add_hazard((w // 2, h // 2), "spike", damage=HAZARD_DAMAGE, lethal=False)
    return builder.build()


def build_power_ghost(seed: int = 111) -> World:
    """L11: Ghost (Phasing 5 turns) — necessary to pass a door; no key provided.

    Single corridor blocked by a locked door; phasing allows bypassing blocking.

    Args:
        seed (int): Deterministic seed stored on resulting ``World``.

    Returns:
        World: Sample world.
    """
    w, h = 13, 9
    builder = _builder(w, h, seed)
    builder.add_agent((1, h // 2), health=5)
    builder.add_exit((w - 2, h // 2))
    for y in range(h):
        if y != h // 2:
            builder.add_wall((w // 2, y))
    builder.add_phasing((2, h // 2 - 3), time=5)  # Ghost
    builder.add_door((w // 2, h // 2), key_id="alpha")  # no key anywhere
    return builder.build()


def build_power_boots(seed: int = 112) -> World:
    """L12: Boots (SpeedBoost budget 2, 5 turns) - useful to cross a 2-tile patrol window safely.

    With 2× speed the agent traverses both tiles of a patrol gap in one action.

    Args:
        seed (int): Deterministic seed stored on resulting ``World``.

    Returns:
        World: Sample world.
    """
    w, h = 13, 9
    builder = _builder(w, h, seed)
    builder.add_agent((1, h // 2), health=1)
    builder.add_exit((w - 2, h // 2))
    for y in range(h):
        if y not in [h // 2, h // 2 + 1]:
            builder.add_wall((w // 2, y))
            builder.add_wall((w // 2 + 1, y))
            builder.add_wall((w // 2 + 2, y))
    builder.add_speed_boost((w // 2 - 1, h // 2 + 1), move_budget=2, time=5)  # Boots
    builder.add_monster(
        (w // 2, h // 2),
        damage=ENEMY_DAMAGE,
        lethal=False,
        patrol_direction="down",
        patrol_speed=1,
    )
    builder.add_monster(
        (w // 2 + 1, h // 2),
        damage=ENEMY_DAMAGE,
        lethal=False,
        patrol_direction="down",
        patrol_speed=1,
    )
    builder.add_monster(
        (w // 2 + 2, h // 2),
        damage=ENEMY_DAMAGE,
        lethal=False,
        patrol_direction="down",
        patrol_speed=1,
    )
    return builder.build()


# -------------------------
# L13: Capstone — integrated gameplay mechanics
# -------------------------


def build_capstone(seed: int = 113) -> World:
    builder = _builder(7, 7, seed)

    builder.add_agent((0, 0), health=5)
    builder.add_wall((3, 0))
    builder.add_wall((5, 0))
    builder.add_wall((1, 1))
    builder.add_wall((1, 2))
    builder.add_wall((3, 2))
    builder.add_wall((4, 2))
    builder.add_wall((6, 2))
    builder.add_wall((0, 3))
    builder.add_wall((3, 3))
    builder.add_wall((5, 3))
    builder.add_core((6, 3), reward=CORE_REWARD, required=True)
    builder.add_key((0, 4), key_id="my_key")
    builder.add_wall((1, 4))
    builder.add_door((3, 4), key_id="my_key")
    builder.add_wall((3, 5))
    builder.add_wall((5, 5))
    builder.add_wall((6, 5))
    builder.add_wall((1, 6))
    builder.add_monster(
        (2, 6),
        damage=ENEMY_DAMAGE,
        patrol_direction="up",
        patrol_speed=1,
    )
    builder.add_wall((3, 6))
    builder.add_exit((6, 6))

    return builder.build()

from __future__ import annotations

from collections.abc import Iterable
from typing import Self, TypeAlias

from grid_universe.core.entity import EntityID
from grid_universe.core.world import World
from grid_universe.plugins.agent.components import Agent
from grid_universe.plugins.ai_greedy_chase.components import GreedyChase
from grid_universe.plugins.ai_path_chase.components import PathChase
from grid_universe.plugins.ai_patrol.components import Patrol
from grid_universe.plugins.appearance.components import Appearance
from grid_universe.plugins.blocking.components import Blocking
from grid_universe.plugins.clock.api import set_clock, set_turn, set_turn_limit
from grid_universe.plugins.damage.components import Damage, Health, LethalDamage
from grid_universe.plugins.doorkey.components import Key, Locked
from grid_universe.plugins.effect.api import limit_components
from grid_universe.plugins.effect.components import Status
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
from grid_universe.plugins.portal.api import link_portals, unpaired_portal
from grid_universe.plugins.position.api import (
    configure_grid,
    refresh_position_index,
    spawn_at,
)
from grid_universe.plugins.push.components import Pushable
from grid_universe.plugins.score.api import set_score, set_step_cost
from grid_universe.plugins.score.components import Reward
from grid_universe.plugins.terminal.api import set_terminal_state

Position: TypeAlias = tuple[int, int]


class WorldBuilder:
    def __init__(self, width: int, height: int) -> None:
        self.width = width
        self.height = height
        self.world = World()
        self._last_entity_id: EntityID | None = None
        configure_grid(self.world, width, height)

    @property
    def last_entity_id(self) -> EntityID:
        if self._last_entity_id is None:
            raise ValueError("No entity has been added")
        return self._last_entity_id

    def with_seed(self, seed: int | None) -> Self:
        configure_grid(self.world, self.width, self.height, seed)
        return self

    def with_score(self, value: int) -> Self:
        set_score(self.world, value)
        return self

    def with_step_cost(self, amount: int) -> Self:
        set_step_cost(self.world, amount)
        return self

    def with_clock(
        self,
        *,
        turn: int = 0,
        turn_limit: int | None = None,
    ) -> Self:
        set_clock(self.world, turn=turn, turn_limit=turn_limit)
        return self

    def with_turn(self, turn: int) -> Self:
        set_turn(self.world, turn)
        return self

    def with_turn_limit(self, turn_limit: int | None) -> Self:
        set_turn_limit(self.world, turn_limit)
        return self

    def with_terminal(
        self,
        *,
        win: bool = False,
        lose: bool = False,
        message: str | None = None,
    ) -> Self:
        set_terminal_state(self.world, win=win, lose=lose, message=message)
        return self

    def add(
        self,
        position: Position | None,
        *components: object,
        entity_id: EntityID | None = None,
    ) -> Self:
        self._add(position, *components, entity_id=entity_id)
        return self

    def _add(
        self,
        position: Position | None,
        *components: object,
        entity_id: EntityID | None = None,
    ) -> EntityID:
        if position is None:
            created_id = self.world.spawn(*components, entity_id=entity_id)
        else:
            created_id = spawn_at(
                self.world, position, *components, entity_id=entity_id
            )
        self._last_entity_id = created_id
        return created_id

    def add_agent(
        self,
        position: Position | None,
        *,
        health: int | None = 5,
        inventory: Iterable[EntityID] = (),
        status: Iterable[EntityID] = (),
        entity_id: EntityID | None = None,
    ) -> Self:
        inventory_ids = set(inventory)
        status_ids = set(status)
        self._validate_existing_ids(inventory_ids, "Inventory item")
        self._validate_existing_ids(status_ids, "Status effect")
        components: list[object] = [
            Agent(),
            Appearance(name="human", priority=0),
            Body(),
            Inventory(inventory_ids),
            Status(status_ids),
        ]
        if health is not None:
            components.append(Health(current=health, max=health))
        self._add(position, *components, entity_id=entity_id)
        return self

    def add_wall(
        self,
        position: Position,
        *,
        entity_id: EntityID | None = None,
    ) -> Self:
        self._add(
            position,
            Appearance(name="wall", background=True, priority=9),
            Blocking(),
            entity_id=entity_id,
        )
        return self

    def add_exit(
        self,
        position: Position,
        *,
        entity_id: EntityID | None = None,
    ) -> Self:
        self._add(
            position,
            Appearance(name="exit", priority=9),
            Exit(),
            entity_id=entity_id,
        )
        return self

    def add_push_goal(
        self,
        position: Position,
        *,
        entity_id: EntityID | None = None,
    ) -> Self:
        self._add(
            position,
            Appearance(name="exit", priority=9),
            PushGoal(),
            entity_id=entity_id,
        )
        return self

    def add_coin(
        self,
        position: Position,
        reward: int | None = None,
        *,
        entity_id: EntityID | None = None,
    ) -> Self:
        components: list[object] = [
            Appearance(name="coin", icon=True, priority=4),
            Collectible(),
            InventoryItem(),
        ]
        if reward is not None:
            components.append(Reward(amount=reward))
        self._add(position, *components, entity_id=entity_id)
        return self

    def add_core(
        self,
        position: Position,
        reward: int | None = None,
        *,
        required: bool = True,
        entity_id: EntityID | None = None,
    ) -> Self:
        components: list[object] = [
            Appearance(name="core", icon=True, priority=4),
            Collectible(),
            InventoryItem(),
        ]
        if reward is not None:
            components.append(Reward(amount=reward))
        if required:
            components.append(Required())
        self._add(position, *components, entity_id=entity_id)
        return self

    def add_key(
        self,
        position: Position | None,
        key_id: str,
        *,
        entity_id: EntityID | None = None,
    ) -> Self:
        self._add(
            position,
            Appearance(name="key", icon=True, priority=4),
            Collectible(),
            InventoryItem(),
            Key(key_id=key_id),
            entity_id=entity_id,
        )
        return self

    def add_door(
        self,
        position: Position,
        key_id: str,
        *,
        entity_id: EntityID | None = None,
    ) -> Self:
        self._add(
            position,
            Appearance(name="door", priority=6),
            Blocking(),
            Locked(key_id=key_id),
            entity_id=entity_id,
        )
        return self

    def add_portal(
        self,
        position: Position,
        *,
        pair: EntityID | None = None,
        entity_id: EntityID | None = None,
    ) -> Self:
        if pair is not None:
            self._validate_existing_ids([pair], "Portal pair")
        portal_id = self._add(
            position,
            Appearance(name="portal", priority=7),
            unpaired_portal(),
            entity_id=entity_id,
        )
        if pair is not None:
            link_portals(self.world, pair, portal_id)
        return self

    def add_box(
        self,
        position: Position,
        *,
        pushable: bool = True,
        patrol_direction: Direction | None = None,
        patrol_speed: int = 1,
        entity_id: EntityID | None = None,
    ) -> Self:
        components: list[object] = [
            Appearance(name="box", priority=2),
            Blocking(),
            Body(),
        ]
        if pushable:
            components.append(Pushable())
        if patrol_direction is not None:
            components.append(Patrol(direction=patrol_direction, speed=patrol_speed))
        self._add(position, *components, entity_id=entity_id)
        return self

    def add_monster(
        self,
        position: Position,
        damage: int = 3,
        *,
        lethal: bool = False,
        patrol_direction: Direction | None = None,
        patrol_speed: int = 1,
        greedy_chase: EntityID | None = None,
        path_chase: EntityID | None = None,
        entity_id: EntityID | None = None,
    ) -> Self:
        components: list[object] = [
            Appearance(name="monster", priority=1),
            Body(),
            Damage(amount=damage),
        ]
        if lethal:
            components.append(LethalDamage())
        if patrol_direction is not None:
            components.append(Patrol(direction=patrol_direction, speed=patrol_speed))
        if greedy_chase is not None:
            self._validate_existing_ids([greedy_chase], "Greedy chase target")
            components.append(GreedyChase(target=greedy_chase))
        if path_chase is not None:
            self._validate_existing_ids([path_chase], "Path chase target")
            components.append(PathChase(target=path_chase))
        self._add(position, *components, entity_id=entity_id)
        return self

    def add_hazard(
        self,
        position: Position,
        appearance: str,
        *,
        damage: int,
        lethal: bool = False,
        priority: int = 7,
        entity_id: EntityID | None = None,
    ) -> Self:
        components: list[object] = [
            Appearance(name=appearance, priority=priority),
            Damage(amount=damage),
        ]
        if lethal:
            components.append(LethalDamage())
        self._add(position, *components, entity_id=entity_id)
        return self

    def add_speed_boost(
        self,
        position: Position | None,
        *,
        move_budget: int,
        time: int | None = None,
        usage: int | None = None,
        entity_id: EntityID | None = None,
    ) -> Self:
        self._add(
            position,
            Appearance(name="boots", icon=True, priority=4),
            Collectible(),
            GrantsSpeedBoost(move_budget=move_budget),
            *limit_components(time=time, usage=usage),
            entity_id=entity_id,
        )
        return self

    def add_immunity(
        self,
        position: Position | None,
        *,
        time: int | None = None,
        usage: int | None = None,
        entity_id: EntityID | None = None,
    ) -> Self:
        self._add(
            position,
            Appearance(name="shield", icon=True, priority=4),
            Collectible(),
            GrantsImmunity(),
            *limit_components(time=time, usage=usage),
            entity_id=entity_id,
        )
        return self

    def add_phasing(
        self,
        position: Position | None,
        *,
        time: int | None = None,
        usage: int | None = None,
        entity_id: EntityID | None = None,
    ) -> Self:
        self._add(
            position,
            Appearance(name="ghost", icon=True, priority=4),
            Collectible(),
            GrantsPhasing(),
            *limit_components(time=time, usage=usage),
            entity_id=entity_id,
        )
        return self

    def build(self) -> World:
        refresh_position_index(self.world)
        return self.world.clone()

    def _validate_existing_ids(
        self,
        entity_ids: Iterable[EntityID],
        description: str,
    ) -> None:
        missing_ids = sorted(set(entity_ids) - self.world.entities)
        if not missing_ids:
            return
        missing = ", ".join(str(entity_id) for entity_id in missing_ids)
        raise ValueError(f"{description} EntityID(s) do not exist: {missing}")

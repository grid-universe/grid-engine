from grid_universe.env import Action

from tests.integration.helpers import grid, step_agent, terminal_state, world_from


def test_lethal_damage_overrides_exit_win_on_same_step() -> None:
    builder = grid(3, 1, objectives=("exit",))
    agent = builder.add_agent((0, 0), health=1).last_entity_id
    builder.add_exit((1, 0))
    builder.add_hazard((1, 0), "lava", damage=0, lethal=True)

    world = step_agent(world_from(builder), agent, Action.RIGHT)

    assert terminal_state(world).lose
    assert not terminal_state(world).win

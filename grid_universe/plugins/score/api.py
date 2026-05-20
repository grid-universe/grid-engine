from grid_universe.core.world import World
from grid_universe.plugins.score.resources import Score, StepCost


def set_score(world: World, value: int) -> None:
    world.resources.set(Score, Score(value))


def set_step_cost(world: World, amount: int) -> None:
    world.resources.set(StepCost, StepCost(amount))


__all__ = ["set_score", "set_step_cost"]

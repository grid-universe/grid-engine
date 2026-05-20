from grid_universe.core.schedule import StopStep
from grid_universe.core.world import World
from grid_universe.plugins.agent.resources import AgentAction
from grid_universe.plugins.damage.components import Dead
from grid_universe.plugins.damage.messages import EntityDied
from grid_universe.plugins.terminal.intents import LoseIntent
from grid_universe.plugins.terminal.resources import TerminalState

AGENT_DEATH_READER = "grid.loss_agent_death.agent_death"


def guard_dead_agent_system(world: World) -> None:
    context = world.resources.get(AgentAction)
    if world.has(context.agent_id, Dead):
        world.resources.get(TerminalState).lose = True
        raise StopStep()


def lose_on_agent_death_system(world: World) -> None:
    context = world.resources.get(AgentAction)
    if any(
        message.entity_id == context.agent_id
        for message in world.messages.read(EntityDied, AGENT_DEATH_READER)
    ):
        world.intents.emit(LoseIntent())

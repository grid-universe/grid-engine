from dataclasses import dataclass

from grid_engine.core.entity import EntityID


@dataclass
class AgentAction:
    action: object
    agent_id: EntityID

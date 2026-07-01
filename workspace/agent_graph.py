from typing import List, Tuple

from .schemas import AgentGraphConfig
from ..agents.task import TaskType

class AgentGraph:
    def __init__(
        self,
        agent_nodes: List[str],
        edges: dict[str,List[Tuple[TaskType, str]]]
    ):
        self.nodes = set(agent_nodes)
        self.edges = edges

    @staticmethod
    def build_from_config( config: AgentGraphConfig):
        return AgentGraph(config.nodes, config.edges)
    

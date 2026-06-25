from typing import List, Tuple
from dataclasses import dataclass
from .schemas import AgentGraphConfig

class AgentGraph:
    def __init__(
        self,
        agent_nodes: List[str],
        edges: dict[str,List[Tuple[str, str]]]
    ):
        self.nodes = set(agent_nodes)
        self.edges = edges

    @staticmethod
    def build_from_config(self, config: AgentGraphConfig):
        return AgentGraph(config.nodes, config.edges)
    
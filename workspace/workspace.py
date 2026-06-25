from typing import List
import json

from .agent_graph import AgentGraph
from ..agents.agent import Agent
from ..memory.memory import Memory
from .schemas import WorkspaceConfig

class Workspace:
    def __init__(self,name: str, repositories: List[str], agents: List[Agent], agent_graph: List[AgentGraph], tools, state, memory: Memory):

        self.name = name
        self.repositories = repositories
        self.agents = agents
        self.agent_graph = agent_graph
        self.tools = tools
        self.state = state
        self.memory = memory

    @staticmethod
    def build_from_config(config_str: str):

        config = WorkspaceConfig.model_validate_json(config_str)

        agents = []
        for agent_conf in config.agents: 
            agent = Agent.builf_from_config(id= f"{config.name}.agents.{agent_conf.role}",config = agent_conf)
            agents.append(agent)

        agent_graph = AgentGraph(config.agent_graph)

        return Workspace(
            name = config.name,
            repositories=config.repositories,
            agents=agents,
            agent_graph= AgentGraph,
            tools=config.tools,
            memory= config.memory
        )
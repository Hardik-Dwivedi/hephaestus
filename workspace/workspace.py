from typing import List

from tools.base import BaseTool
from agents.agent import Agent
from memory.memory import Memory
from workspace.schemas import WorkspaceConfig
from workspace.task import TaskCatalog
from orchestrator.orchestrator import Orchestrator
from orchestrator.interpreter import LanguageInterpreter
from agents.agent_factory import AgentFactory
from tools.factory import ToolFactory
from models.schema import ModelConfig

class Workspace:
    def __init__(self,name: str, repositories: List[str], agents: dict[str, Agent],tools: dict[str, BaseTool], memory: Memory, task_catalog: TaskCatalog, orchestrator: Orchestrator):
        self.name = name
        self.repositories = repositories
        self.agents = agents
        self.tools = tools
        self.memory = memory
        self.task_catalog = task_catalog
        self._orchestrator = orchestrator

    @classmethod
    def build_from_config(cls, config_dict: dict):

        config = WorkspaceConfig.model_validate(config_dict)
        catalog = TaskCatalog(definitions= config.task_definitions)
        mem = Memory.build_from_logs(config.memory)
        tools = ToolFactory.build_all(tool_names= config.tools)
        
        interpreter = LanguageInterpreter(
            ModelConfig(provider="mock", model="mock-model"),
            catalog._descriptions,
        )
        orc = Orchestrator(language_interpreter= interpreter)
        
        agents = AgentFactory.build_all(
            workspace_name=config.name,
            available_tools=list(tools.keys()),
            configs=config.agents,
            proposal_queue=orc.proposal_queue,
            memory=mem,
            task_catalog_description=catalog._descriptions,
        )

        workspace = Workspace(
            name = config.name,
            repositories=config.repositories,
            agents=agents,
            task_catalog= catalog,
            tools= tools,
            memory= mem,
            orchestrator= orc
        )
        
        orc.bind_workspace(workspace)

        return workspace

from typing import List
import asyncio
from pathlib import Path

from tools.base import BaseTool
from nodes.agents.agent import Agent
from memory.memory import Memory
from workspace.schemas import WorkspaceConfig
from tasks.task import TaskCatalog
from orchestrator.orchestrator import Orchestrator
from orchestrator.interpreter import LanguageInterpreter
from nodes.agents.factory import AgentFactory
from tools.factory import ToolFactory
from orchestrator.interface import Interface
from nodes.agents.proposal_publisher import ProposalPublisher

class Workspace:
    def __init__(self,name: str, repositories: List[str], agents: dict[str, Agent],tools: dict[str, BaseTool], memory: Memory, task_catalog: TaskCatalog,interface: Interface,  orchestrator: Orchestrator, config: WorkspaceConfig):
        self.name = name
        self.root_dir = config.root_dir
        self.repositories = repositories
        self.agents = agents
        self.tools = tools
        self.memory = memory
        self.task_catalog = task_catalog
        self.orchestrator = orchestrator
        self.config = config
        self.interface = interface

    @classmethod
    def build_from_config(cls, config_dict: dict):

        config = WorkspaceConfig.model_validate(config_dict)
        catalog = TaskCatalog.build_from_config(config.tasks)
        tools = ToolFactory.build_all(tool_names= config.tools)
        interpreter = LanguageInterpreter(config.interpreter, catalog.description)
        orc = Orchestrator(language_interpreter= interpreter)
        mem = Memory({})

        agents = AgentFactory.build_all(
            workspace_name=config.name,
            available_tools=tools,
            configs=config.agents,
            proposal_queue=orc.proposal_queue,
            memory=mem,
            task_catalog_description=catalog.description,
        )

        workspace = Workspace(
            name = config.name,
            repositories=config.repositories,
            agents=agents,
            task_catalog= catalog,
            tools= tools,
            memory= mem,
            orchestrator= orc,
            config= config
        )
        
        interface = Interface(ProposalPublisher(orc.proposal_queue), memory= mem)
        orc.bind_workspace(workspace)

        return workspace

    def snapshot(self):
        return {
            "state" : {
                "orchestration": self.orchestrator.snapshot(),
                "memory": self.memory.generate_log()
            }
        }
    
    def restore(self, snapshot: dict) -> "Workspace":
        """
        Reconstruct a Workspace from a persisted snapshot.
        """

        state = snapshot["state"]

        # Restore persistent runtime state
        self.memory.restore(state["memory"])
        self.orchestrator.restore(state["orchestration"])


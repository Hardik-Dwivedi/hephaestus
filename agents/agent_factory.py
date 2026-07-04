from uuid import uuid4

from memory.memory import Memory
from tools.library import ToolLibrary

from orchestrator.message_queue import ProposalQueue
from agents.agent import Agent
from agents.proposal_publisher import ProposalPublisher
from agents.schemas import AgentConfig
from models.factory import ModelFactory
from workspace.task import TaskCatalog


class AgentFactory:
    
    @classmethod
    def build(cls, workspace_name: str, config: AgentConfig,memory: Memory, available_tools: list[str], proposal_queue: ProposalQueue, task_catalog_description: str = "") -> Agent:

        agent_id = f"{workspace_name}.agents.{config.role}.{uuid4().hex[:8]}"
        
        model = ModelFactory.build(config.model)
        publisher = ProposalPublisher(queue= proposal_queue)
       
        tools = {}
        
        for tool_name in config.tools:
            if tool_name not in available_tools:
                raise ValueError(f"Tools {tool_name} not available.")
            tools[tool_name] = ToolLibrary.get(tool_name).get_schema()
        
        return Agent(
            id=agent_id,
            role= config.role,
            model=model,
            tool_descriptions= tools,
            task_catalog_description=task_catalog_description,
            publisher= publisher,
            memory= memory
        )
    
    @classmethod
    def build_all(
        cls,
        workspace_name: str,
        configs: list[AgentConfig],
        memory: Memory,
        available_tools: list[str],
        proposal_queue: ProposalQueue,
        task_catalog_description: str = "",
    ) -> dict[str, Agent]:

        agents = {}

        for config in configs:
            agent = cls.build(
                workspace_name=workspace_name,
                config=config,
                available_tools=available_tools,
                proposal_queue=proposal_queue,
                memory=memory,
                task_catalog_description=task_catalog_description,
            )
            agents[agent._id] = agent

        return agents

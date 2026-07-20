from uuid import uuid4

from memory.memory import Memory
from tools.factory import ToolFactory

from orchestrator.message_queue import ProposalQueue
from workers.agents.agent import Agent
from workers.agents.proposal_publisher import ProposalPublisher
from workers.agents.standard_configs import CORE_PLANNER_CONFIG, CORE_REVIEWER_CONFIG
from workers.agents.schema import AgentConfig, AgentRole
from models.factory import ModelFactory
from tools.base import BaseTool

class AgentFactory:
    
    @classmethod
    def build(cls, workspace_name: str, config: AgentConfig,memory: Memory, available_tools: dict[str, BaseTool], proposal_queue: ProposalQueue, task_catalog_description: str = "") -> Agent:

        agent_id = f"{workspace_name}.agents.{config.role.value}.{uuid4().hex[:8]}"
        
        model = ModelFactory.build(config.model)
        publisher = ProposalPublisher(queue= proposal_queue)
       
        tools = {}
        
        for tool_name in config.tools:
            if tool_name not in available_tools.keys():
                raise ValueError(f"Tools {tool_name} not available.")
            tools[tool_name] = available_tools[tool_name].get_schema()
        
        return Agent(
            id=agent_id,
            role= config.role,
            model=model,
            tool_descriptions= tools,
            task_catalog_description=task_catalog_description,
            publisher= publisher,
            memory= memory,
            config= config
        )
    
    @classmethod
    def build_all(
        cls,
        workspace_name: str,
        configs: list[AgentConfig],
        memory: Memory,
        available_tools: dict[str, BaseTool],
        proposal_queue: ProposalQueue,
        task_catalog_description: str = "",
    ) -> dict[str, Agent]:

        agents = {}

        planner_found = False
        for config in configs:
            if config.role == AgentRole.PLANNER:
                planner_found = True
        
        if not planner_found:
            PLANNER = cls._build_core_planner(workspace_name, memory, available_tools, proposal_queue, task_catalog_description)
            agents[PLANNER.id] = PLANNER

        reviewer_found = False
        for config in configs:
            if config.role == AgentRole.REVIEWER:
                reviewer_found = True
        
        if not reviewer_found:
            REVIEWER = cls._build_core_reviewer(workspace_name, memory, available_tools, proposal_queue, task_catalog_description)
            agents[REVIEWER.id] = REVIEWER

        for config in configs:
            agent = cls.build(
                workspace_name=workspace_name,
                config=config,
                available_tools=available_tools,
                proposal_queue=proposal_queue,
                memory=memory,
                task_catalog_description=task_catalog_description,
            )
            agents[agent.id] = agent

        return agents

    @classmethod
    def _build_core_planner(cls, workspace_name: str, memory: Memory, available_tools: dict[str, BaseTool], proposal_queue: ProposalQueue, task_catalog_description: str = ""):

        PLANNER = cls.build(workspace_name, CORE_PLANNER_CONFIG, memory= memory, available_tools= available_tools, proposal_queue= proposal_queue, task_catalog_description= task_catalog_description)

        return PLANNER
    
    @classmethod
    def _build_core_reviewer(cls, workspace_name: str, memory: Memory, available_tools: dict[str, BaseTool], proposal_queue: ProposalQueue, task_catalog_description: str = ""):

        
        REVIEWER = cls.build(workspace_name, CORE_REVIEWER_CONFIG, memory= memory, available_tools= available_tools, proposal_queue= proposal_queue, task_catalog_description= task_catalog_description)

        return REVIEWER


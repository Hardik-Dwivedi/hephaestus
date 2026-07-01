from uuid import uuid4

from tools.library import ToolLibrary

from orchestrator.message_queue import ProposalQueue
from agents.agent import Agent
from agents.proposal_publisher import ProposalPublisher
from agents.schemas import AgentConfig
from models.factory import ModelFactory


class AgentFactory:
    
    @classmethod
    def build(cls, workspace_name: str, config: AgentConfig,available_tools: list[str], proposal_queue: ProposalQueue) -> Agent:

        agent_id = f"{workspace_name}.agents.{config.role}.{uuid4().hex[:8]}"
        
        model = ModelFactory.build(config.model_config)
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
            publisher= publisher 
        )
    
    @classmethod
    def build_all(
        cls,
        workspace_name: str,
        configs: list[AgentConfig],
        available_tools: list[str],
        proposal_queue: ProposalQueue
    ) -> dict[str, Agent]:

        agents = {}

        for config in configs:
            agent = cls.build(workspace_name= workspace_name,config = config, available_tools= available_tools, proposal_queue= proposal_queue)
            agents[agent._id] = agent

        return agents

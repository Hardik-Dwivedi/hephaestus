from uuid import uuid4

from ..orchestrator.message_queue import ProposalQueue
from .agent import Agent
from .proposal_publisher import ProposalPublisher
from .schemas import AgentConfig
from ..models.factory import ModelFactory


class AgentFactory:
    
    @classmethod
    def build(cls, workspace_name: str, config: AgentConfig, proposal_queue: ProposalQueue) -> Agent:

        agent_id = f"{workspace_name}.agents.{config.role}.{uuid4().hex[:8]}"

        model = ModelFactory.build(config.model_config)
        publisher = ProposalPublisher(queue= proposal_queue)

        return Agent(
            id=agent_id,
            role= config.role,
            model=model,
            tools= config.tools,
            publisher= publisher 
        )
    
    @classmethod
    def build_all(
        cls,
        workspace_name: str,
        configs: list[AgentConfig],
        proposal_queue: ProposalQueue
    ) -> dict[str, Agent]:

        agents = {}

        for config in configs:
            agent = cls.build(workspace_name, config, proposal_queue)
            agents[agent.id] = agent

        return agents

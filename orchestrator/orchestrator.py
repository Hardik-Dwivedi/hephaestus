from __future__ import annotations 
from datetime import datetime
from uuid import UUID, uuid4
import asyncio

from models.response_schema import ResponseSchema
from workspace.task import  TaskLog, TaskProposal,  Task, TaskStatus, TaskType
from agents.agent import Agent
from memory.action import Action
from orchestrator.interpreter import LanguageInterpreter
from orchestrator.message_queue import ProposalQueue

class Orchestrator:

    def __init__(
        self,
        language_interpreter: LanguageInterpreter
    ):
        self._workspace: Workspace = None
        self._interpreter: LanguageInterpreter = language_interpreter
        self.proposal_queue: ProposalQueue = ProposalQueue()

        self._running = False 
    
    def bind_workspace(self, workspace: Workspace):
        if self._workspace is not None:
            raise RuntimeError("Orchestrator already bound to workspace.")

        self._workspace = workspace

    async def run(self):
        self._agent_tasks = [
            asyncio.create_task(agent.run())
            for agent in self._workspace.agents.values()
        ]

        self._running = True

        while self._running:
            proposal = await self.proposal_queue.pop()

            if proposal.task_type == TaskType.CONCLUDE:
                action_summary = "\n".join(proposal.memory)

                self._workspace.memory.complete_action(
                    action_id=proposal.action_id,
                    summary=action_summary,
                )
                continue

            task = self._create_task(proposal)

            worker = self._workspace.agents[task.agent_id]
            await worker.add_task(task)

    async def init_action(self, command):
        current_datetime = datetime.now()
        init_response = await self._interpreter.interpret(command, ResponseSchema)
        
        action_id = str(uuid4())
        root_task = Task(
                id=f"{action_id}.task.ROOT.0",
                action_id= action_id,
                parent_task_id= None,
                agent_id= "ROOT",
                task_type= TaskType.PLAN,
                objective= command, 
                context= {"Instruction": "Executing the commands specified in the objective."},
                status= TaskStatus.COMPLETED
            )

        root_log = root_task.generateLog()
        root_log.summary = init_response.summary

        action = Action(
            id=action_id,
            start_datetime=current_datetime,
            task_logs={root_log.id: root_log},
            summary=root_log.summary,
        )
        self._workspace.memory.add_action(action)

        task_proposal_1 = TaskProposal(
                action_id= action_id,
                proposer_agent_id= "ROOT",
                parent_task_id= root_task.id,
                objective= init_response.objective,
                context= init_response.context,
                task_type= init_response.task_type,
                memory= [root_log.summary]
               )
        await self.proposal_queue.push(proposal= task_proposal_1)

    def _create_task(
        self,
        proposal: TaskProposal,
    ) -> Task:

        definition = self._workspace.task_catalog.definition(proposal.task_type)

        agent = self._resolve_agent(definition.agent_role)

        task_count = self._workspace.memory.get_action(proposal.action_id).num_tasks()

        return Task(
            id=f"{proposal.action_id}.{proposal.task_type}.{task_count}",
            action_id=proposal.action_id,
            parent_task_id=proposal.parent_task_id,
            agent_id=agent.id,
            objective=proposal.objective,
            task_type=proposal.task_type,
            context=proposal.context,
            memory=proposal.memory,
            status=TaskStatus.PENDING,
            timestamp=datetime.now(),
        )

    def _resolve_agent(self, agent_role) -> Agent:
        for agent in self._workspace.agents.values():
            if agent.role == agent_role:
                return agent

        raise KeyError(f"Agent with role '{agent_role}' not found.")

from __future__ import annotations 
from datetime import datetime
from uuid import UUID, uuid4
import asyncio
from typing import TYPE_CHECKING
import json

from models.response_schema import ResponseSchema
from tasks.task import  TaskLog, TaskProposal,  Task, TaskStatus, TaskType, ToolProposal
from nodes.agents.agent import Agent
from memory.action import Action
from orchestrator.interpreter import LanguageInterpreter
from orchestrator.message_queue import ProposalQueue
from orchestrator.pending_interactions import PendingInteraction

if TYPE_CHECKING:
    from workspace.workspace import Workspace

class Orchestrator:

    def __init__(
        self,
        language_interpreter: LanguageInterpreter
    ):
        self.workspace: "Workspace" = None

        self._interpreter: LanguageInterpreter = language_interpreter
        self.proposal_queue: ProposalQueue = ProposalQueue()
        self._running = False 
    
    def bind_workspace(self, workspace: "Workspace"):
        if self.workspace is not None:
            raise RuntimeError("Orchestrator already bound to workspace.")

        self.workspace = workspace

    async def run(self):
        self._agent_tasks = [
            asyncio.create_task(agent.run())
            for agent in self.workspace.agents.values()
        ]

        self._running = True

        try:
            while self._running:
                proposal = await self.proposal_queue.pop()

                if proposal.task_type == TaskType.CONCLUDE:
                    action_summary = "\n".join(proposal.memory)

                    self.workspace.memory.complete_action(
                        action_id=proposal.action_id,
                        summary=action_summary,
                    )
                    continue

                if proposal.tool is not None:
                    review_proposal = await self._handle_tool_request(proposal)
                    
                    if review_proposal:
                        await self.proposal_queue.push(review_proposal)
                    continue

                task = self._create_task_for_agent(proposal)

                worker = self.workspace.agents[task.agent_id]
                await worker.add_task(task)
        finally:
            await self.stop()

    async def stop(self):
        if not self._running:
            return

        self._running = False

        for agent_task in getattr(self, "_agent_tasks", []):
            agent_task.cancel()

        if getattr(self, "_agent_tasks", None):
            await asyncio.gather(*self._agent_tasks, return_exceptions=True)

    def snapshot(self):
        return {
            "proposal_queue": self.proposal_queue.snapshot(),
            "running": self._running,
            "agent_states": {
                agent_id: agent.snapshot()
                for agent_id, agent in self.workspace.agents.items()
            },
        }

    def restore(self, state: dict) -> None:
        self.proposal_queue.restore(state.get("proposal_queue", []))
        for agent_id, agent in self.workspace.agents.items():
            agent.restore(state.get("agent_states", {}).get(agent_id, {}))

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
                context= "Execute the commands described in the objective.  ",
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
        self.workspace.memory.add_action(action)
        task_proposal_1 = TaskProposal(
                action_id= action_id,
                proposer_agent_id= "ROOT",
                parent_task_id= root_task.id,
                objective= init_response.objective,
                context= init_response.context,
                task_type= init_response.task_type,
                memory= [root_log.summary],
               )
        await self.proposal_queue.push(task_proposal_1)

    def _create_task_for_agent(
        self,
        proposal: TaskProposal,
    ) -> Task:

        definition = self.workspace.task_catalog.get_definition(proposal.task_type)

        agent = self._resolve_agent(definition.category.agent_role)

        return self._create_task(proposal, agent.id, status= TaskStatus.PENDING)

    def _resolve_agent(self, agent_role) -> Agent:
        for agent in self.workspace.agents.values():
            if agent.role == agent_role:
                return agent

        raise KeyError(f"Agent with role '{agent_role}' not found.")

    def _create_task(self, proposal: TaskProposal, agent_id: str, status: TaskStatus):
        task_count = self.workspace.memory.get_action(proposal.action_id).num_tasks()

        print(proposal.context)
        return Task(
            id=f"{proposal.action_id}.{proposal.task_type.value}.{task_count}",
            action_id=proposal.action_id,
            parent_task_id=proposal.parent_task_id,
            agent_id=agent_id,
            objective=proposal.objective,
            task_type=proposal.task_type,
            context=proposal.context,
            memory=proposal.memory,
            status=status,
            timestamp=datetime.now(),
        )
    
    async def _handle_tool_request(self, proposal: TaskProposal) -> TaskProposal | None:
        tool_spec = proposal.tool
        tool = self.workspace.tools[tool_spec.tool_name]

        task = self._create_task(proposal, "ROOT", TaskStatus.PENDING)

        mem = self.workspace.memory
        mem.get_action(task.action_id).append_log(task.generateLog())

        mem.log_task_running(task)

        print(tool_spec.arguments)
        result = tool.execute(**tool_spec.arguments)
        if isinstance(result.output, PendingInteraction):
            self._pending_interactions[result.output.id] = result.output
        else:
            mem.log_task_completed(task, summary= f"Tool {tool.name} executed sucessfully.")

            proposal_mem = task.memory.copy()

            if self.workspace.task_catalog.get_policy(proposal.task_type):
                return TaskProposal(
                    action_id= task.action_id,
                    parent_task_id= task.id,
                    proposer_agent_id= "ROOT",
                    objective= "Review the output of task performed",
                    context= str(output),
                    memory= proposal_mem,
                    task_type= TaskType.REVIEW
                )




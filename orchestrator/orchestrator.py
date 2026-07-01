from datetime import datetime
from uuid import UUID, uuid4

from workspace.workspace import Workspace

from ..workspace.task import  TaskLog, TaskProposal,  Task

from ..agents.agent import Agent
from ..models.schema import ResponseSchema
from ..memory.action import Action
from .interpreter import LanguageInterpreter
from .proposal_queue import ProposalQueue

class Orchestrator:

    def __init__(
        self,
        language_interpreter: LanguageInterpreter
    ):
        self._workspace: Workspace = None
        self._interpreter: LanguageInterpreter = language_interpreter
        self.proposal_queue: ProposalQueue = ProposalQueue()
    
    def bind_workspace(self, workspace: Workspace):
        if self._workspace is not None:
            raise RuntimeError("Orchestrator already bound to workspace.")

        self._workspace = workspace

    async def init_action(self, command):
        current_datetime = datetime.now()
        init_response: ResponseSchema = await self._interpreter.interpret(command)
        
        action_id: UUID = uuid4()
        root_task = Task(
                id=f"{action_id}.task.ROOT.0",
                action_id= action_id,
                parent_task_id= None,
                agent_id= self.root_agent_id,
                objective= "Interpret the command.",
                context= {"command": command},
                status= TaskLog.COMPLETE
            )

        root_log = root_task.generateLog(current_datetime)
        root_log.summary = init_response.summary

        action = Action(id = action_id,start_datetime= current_datetime, root_task_log= root_log, summary= root_log.summary)
        self.memory.addAction(action)

        task1 = TaskProposal(
                action_id= action_id,
                agent_id= self.root_agent_id,
                parent_task_id= root_task.id,
                objective= init_response.objective,
                context= init_response.context,
                task_type= init_response.task_type,
                memory= {}
               )
       
    def run(self):
        self.running = True

        while self.running:
            while not self.proposal_queue.empty():
                proposal = self.proposal_queue.pop()
                task_from_proposal: Task = self._create_task(proposal)
                
                worker_agent = self.agents[task_from_proposal.agent_id]

                


    def _create_task(
        self,
        proposal: TaskProposal,
    ) -> Task:

        definition = self.workspace.task_definitions[proposal.task_type]

        agent = self._resolve_agent(definition.agent_class)

        task_count = self.memory.get_action(proposal.action_id).num_tasks()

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

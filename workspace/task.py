from argparse import Action
from enum import Enum
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Any, Optional

from agents.schemas import AgentClass

class TaskCategory(str, Enum):
    PLANNING = "planning"
    ANALYSIS = "analysis"
    CODING = "coding"
    VERIFICATION = "verification"
    WORKSPACE = "workspace"
    USER = "user"

class TaskType(str, Enum):
    PLAN = "plan"
    DECOMPOSE = "decompose"
    REPLAN = "replan"
    CONCLUDE = "conclude"

    ANALYZE_CODE = "analyze_code"
    SEARCH_CODEBASE = "search_codebase"
    READ_FILE = "read_file"
    READ_DIRECTORY = "read_directory"
    RESEARCH = "research"

    WRITE_CODE = "write_code"
    MODIFY_CODE = "modify_code"
    GENERATE_TESTS = "generate_tests"
    REFACTOR = "refactor"

    REVIEW = "review"
    RUN_TESTS = "run_tests"
    STATIC_ANALYSIS = "static_analysis"

    WRITE_TO_FILE = "write_to_file"
    DELETE_FILE = "delete_file"
    CREATE_FILE = "create_file"
    COMMIT = "commit"
    PUSH = "push"
    RUN_COMMAND = "run_command"

    REQUEST_PERMISSION = "request_permission"
    REQUEST_INFORMATION = "request_information"
    REQUEST_CONFIRMATION = "request_confirmation"


class TaskPolicy(BaseModel):
    requires_review: bool = False
    requires_permission: bool = False
    auto_execute: bool = True
    max_retries: int = 3

class TaskDefinition(BaseModel):
    category: TaskCategory
    description: str
    agent_role: str
    policy: TaskPolicy

class TaskCatalog:

    def __init__(
        self,
        definitions: dict[TaskType, TaskDefinition]
    ):
        self._definitions = definitions
        self._descriptions = self._build_catalog_description() 

    def definition(self, task_type: TaskType) -> TaskDefinition:
        return self._definitions[task_type]

    def _build_catalog_description(self) -> str:

        sections = []

        for category in TaskCategory:

            category_tasks = [
                (task_type, definition)
                for task_type, definition in self._definitions.items()
                if definition.category == category
            ]

            if not category_tasks:
                continue

            lines = [
                f"{category.value.upper()} TASKS",
                "-" * (len(category.value) + 6)
            ]

            for task_type, definition in category_tasks:
                lines.append(
                    f"- {task_type.value}: {definition.description}"
                )

            sections.append("\n".join(lines))

        return "\n\n".join(sections) 


class TaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"

class TaskLog(BaseModel):
    """
    Immutable record of a task state transition.
    """

    id: str

    task_id: str
    action_id: str

    agent_id: str

    status: TaskStatus

    summary: str = ""

    timestamp: datetime 

class TaskProposal(BaseModel):
    """
    Produced by an agent. It represents work that the orchestrator
    may choose to schedule.
    """

    action_id: str = "ROOT"
    parent_task_id: str | None = None
    proposer_agent_id: str

    objective: str
    task_type: TaskType

    context: dict[str, Any] = Field(default_factory=dict)
    memory: list[str] = Field(default_factory= list)

class Task(BaseModel):
    """
    Managed by the orchestrator.
    """

    id: str

    action_id: str
    parent_task_id: Optional[str] = None

    agent_id: str

    objective: str
    task_type: TaskType

    context: dict[str, Any] = Field(default_factory=dict)
    memory: list[str] = Field(default_factory=list)

    status: TaskStatus
    log_count: int  = 0

        
    def generateLog(self):
        
        log = TaskLog(
                id = f"{self.id}.log.{self.log_count}",
                action_id= self.action_id,
                task_id= self.id,
                agent_id= self.agent_id,
                status= self.status,
                timestamp= datetime.now() 
                )
        self.log_count += 1
        return log

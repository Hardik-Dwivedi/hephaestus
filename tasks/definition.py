from enum import Enum

from pydantic import BaseModel

from tasks.category import TASK_CATEGORIES, TaskCategory, TaskCategoryName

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

    @classmethod
    def description_for(cls, task_type: "TaskType") -> str:
        return TASK_TYPE_DESCRIPTIONS[task_type]

    @classmethod
    def category(cls, task_type: "TaskType") -> TaskCategory:
        return TASK_TYPE_CATEGORY[task_type]
    
    @classmethod
    def set_policy(cls, task_type: "TaskType", policy: "TaskPolicy") -> "TaskDefinition":
        return TaskDefinition(
            category= cls.category(task_type),
            description= cls.description_for(task_type),
            policy= policy
        )

TASK_TYPE_DESCRIPTIONS: dict[TaskType, str] = {
    TaskType.PLAN: "Break an objective into a concrete plan.",
    TaskType.DECOMPOSE: "Split a larger objective into smaller executable tasks.",
    TaskType.REPLAN: "Adjust the plan based on new information or failures.",
    TaskType.CONCLUDE: "Summarize completion and close out the action.",
    TaskType.ANALYZE_CODE: "Inspect code and explain behavior, issues, or risks.",
    TaskType.SEARCH_CODEBASE: "Find relevant symbols, files, or patterns in the codebase.",
    TaskType.READ_FILE: "Read and interpret the contents of a specific file.",
    TaskType.READ_DIRECTORY: "Inspect the contents of a directory.",
    TaskType.RESEARCH: "Gather background information before making a change.",
    TaskType.WRITE_CODE: "Implement new code for the requested behavior.",
    TaskType.MODIFY_CODE: "Update existing code without rewriting the whole file.",
    TaskType.GENERATE_TESTS: "Create tests for the requested behavior.",
    TaskType.REFACTOR: "Improve code structure without changing behavior.",
    TaskType.REVIEW: "Review work for correctness, gaps, and quality.",
    TaskType.RUN_TESTS: "Execute tests and report the results.",
    TaskType.STATIC_ANALYSIS: "Run static analysis or lint-style checks.",
    TaskType.WRITE_TO_FILE: "Write content to a file in the workspace.",
    TaskType.DELETE_FILE: "Delete a file from the workspace.",
    TaskType.CREATE_FILE: "Create a new file in the workspace.",
    TaskType.COMMIT: "Create a git commit for the current changes.",
    TaskType.PUSH: "Push the current branch to the remote repository.",
    TaskType.RUN_COMMAND: "Execute a shell command in the workspace environment.",
    TaskType.REQUEST_PERMISSION: "Ask for approval before performing a restricted action.",
    TaskType.REQUEST_INFORMATION: "Ask the user for missing information.",
    TaskType.REQUEST_CONFIRMATION: "Ask the user to confirm a decision or action.",
}

TASK_TYPE_CATEGORY: dict[TaskType, TaskCategory] = {
    TaskType.PLAN: TASK_CATEGORIES[TaskCategoryName.PLANNING],
    TaskType.DECOMPOSE: TASK_CATEGORIES[TaskCategoryName.PLANNING],
    TaskType.REPLAN: TASK_CATEGORIES[TaskCategoryName.PLANNING],
    TaskType.CONCLUDE: TASK_CATEGORIES[TaskCategoryName.VERIFICATION],
    TaskType.ANALYZE_CODE: TASK_CATEGORIES[TaskCategoryName.ANALYSIS],
    TaskType.SEARCH_CODEBASE: TASK_CATEGORIES[TaskCategoryName.ANALYSIS],
    TaskType.READ_FILE: TASK_CATEGORIES[TaskCategoryName.ANALYSIS],
    TaskType.READ_DIRECTORY: TASK_CATEGORIES[TaskCategoryName.ANALYSIS],
    TaskType.RESEARCH: TASK_CATEGORIES[TaskCategoryName.ANALYSIS],
    TaskType.WRITE_CODE: TASK_CATEGORIES[TaskCategoryName.CODING],
    TaskType.MODIFY_CODE: TASK_CATEGORIES[TaskCategoryName.CODING],
    TaskType.GENERATE_TESTS: TASK_CATEGORIES[TaskCategoryName.CODING],
    TaskType.REFACTOR: TASK_CATEGORIES[TaskCategoryName.CODING],
    TaskType.REVIEW: TASK_CATEGORIES[TaskCategoryName.VERIFICATION],
    TaskType.RUN_TESTS: TASK_CATEGORIES[TaskCategoryName.VERIFICATION],
    TaskType.STATIC_ANALYSIS: TASK_CATEGORIES[TaskCategoryName.VERIFICATION],
    TaskType.WRITE_TO_FILE: TASK_CATEGORIES[TaskCategoryName.TOOL],
    TaskType.DELETE_FILE: TASK_CATEGORIES[TaskCategoryName.TOOL],
    TaskType.CREATE_FILE: TASK_CATEGORIES[TaskCategoryName.TOOL],
    TaskType.COMMIT: TASK_CATEGORIES[TaskCategoryName.TOOL],
    TaskType.PUSH: TASK_CATEGORIES[TaskCategoryName.TOOL],
    TaskType.RUN_COMMAND: TASK_CATEGORIES[TaskCategoryName.TOOL],
    TaskType.REQUEST_PERMISSION: TASK_CATEGORIES[TaskCategoryName.TOOL],
    TaskType.REQUEST_INFORMATION: TASK_CATEGORIES[TaskCategoryName.TOOL],
    TaskType.REQUEST_CONFIRMATION: TASK_CATEGORIES[TaskCategoryName.TOOL],
}

class TaskPolicy(BaseModel):
    requires_review: bool = False
    requires_permission: bool = False
    auto_execute: bool = True
    max_retries: int = 3

class TaskDefinition(BaseModel):
    category: TaskCategory
    description: str
    policy: TaskPolicy

STANDARD_TASK_DEFINITIONS: dict[TaskType, TaskDefinition] = {
    TaskType.PLAN: TaskDefinition(
        category=TaskType.category(TaskType.PLAN),
        description=TaskType.description_for(TaskType.PLAN),
        policy=TaskPolicy(max_retries=2),
    ),
    TaskType.DECOMPOSE: TaskDefinition(
        category=TaskType.category(TaskType.DECOMPOSE),
        description=TaskType.description_for(TaskType.DECOMPOSE),
        policy=TaskPolicy(max_retries=2),
    ),
    TaskType.REPLAN: TaskDefinition(
        category=TaskType.category(TaskType.REPLAN),
        description=TaskType.description_for(TaskType.REPLAN),
        policy=TaskPolicy(max_retries=2),
    ),
    TaskType.CONCLUDE: TaskDefinition(
        category=TaskType.category(TaskType.CONCLUDE),
        description=TaskType.description_for(TaskType.CONCLUDE),
        policy=TaskPolicy(auto_execute=True, max_retries=1),
    ),
    TaskType.ANALYZE_CODE: TaskDefinition(
        category=TaskType.category(TaskType.ANALYZE_CODE),
        description=TaskType.description_for(TaskType.ANALYZE_CODE),
        policy=TaskPolicy(max_retries=3),
    ),
    TaskType.SEARCH_CODEBASE: TaskDefinition(
        category=TaskType.category(TaskType.SEARCH_CODEBASE),
        description=TaskType.description_for(TaskType.SEARCH_CODEBASE),
        policy=TaskPolicy(max_retries=3),
    ),
    TaskType.READ_FILE: TaskDefinition(
        category=TaskType.category(TaskType.READ_FILE),
        description=TaskType.description_for(TaskType.READ_FILE),
        policy=TaskPolicy(max_retries=2),
    ),
    TaskType.READ_DIRECTORY: TaskDefinition(
        category=TaskType.category(TaskType.READ_DIRECTORY),
        description=TaskType.description_for(TaskType.READ_DIRECTORY),
        policy=TaskPolicy(max_retries=2),
    ),
    TaskType.RESEARCH: TaskDefinition(
        category=TaskType.category(TaskType.RESEARCH),
        description=TaskType.description_for(TaskType.RESEARCH),
        policy=TaskPolicy(max_retries=2),
    ),
    TaskType.WRITE_CODE: TaskDefinition(
        category=TaskType.category(TaskType.WRITE_CODE),
        description=TaskType.description_for(TaskType.WRITE_CODE),
        policy=TaskPolicy(requires_review=True, max_retries=3),
    ),
    TaskType.MODIFY_CODE: TaskDefinition(
        category=TaskType.category(TaskType.MODIFY_CODE),
        description=TaskType.description_for(TaskType.MODIFY_CODE),
        policy=TaskPolicy(requires_review=True, max_retries=3),
    ),
    TaskType.GENERATE_TESTS: TaskDefinition(
        category=TaskType.category(TaskType.GENERATE_TESTS),
        description=TaskType.description_for(TaskType.GENERATE_TESTS),
        policy=TaskPolicy(requires_review=True, max_retries=3),
    ),
    TaskType.REFACTOR: TaskDefinition(
        category=TaskType.category(TaskType.REFACTOR),
        description=TaskType.description_for(TaskType.REFACTOR),
        policy=TaskPolicy(requires_review=True, max_retries=3),
    ),
    TaskType.REVIEW: TaskDefinition(
        category=TaskType.category(TaskType.REVIEW),
        description=TaskType.description_for(TaskType.REVIEW),
        policy=TaskPolicy(auto_execute=True, max_retries=2),
    ),
    TaskType.RUN_TESTS: TaskDefinition(
        category=TaskType.category(TaskType.RUN_TESTS),
        description=TaskType.description_for(TaskType.RUN_TESTS),
        policy=TaskPolicy(max_retries=2),
    ),
    TaskType.STATIC_ANALYSIS: TaskDefinition(
        category=TaskType.category(TaskType.STATIC_ANALYSIS),
        description=TaskType.description_for(TaskType.STATIC_ANALYSIS),
        policy=TaskPolicy(max_retries=2),
    ),
    TaskType.WRITE_TO_FILE: TaskDefinition(
        category=TaskType.category(TaskType.WRITE_TO_FILE),
        description=TaskType.description_for(TaskType.WRITE_TO_FILE),
        policy=TaskPolicy(max_retries=3),
    ),
    TaskType.DELETE_FILE: TaskDefinition(
        category=TaskType.category(TaskType.DELETE_FILE),
        description=TaskType.description_for(TaskType.DELETE_FILE),
        policy=TaskPolicy(requires_permission=True, max_retries=2),
    ),
    TaskType.CREATE_FILE: TaskDefinition(
        category=TaskType.category(TaskType.CREATE_FILE),
        description=TaskType.description_for(TaskType.CREATE_FILE),
        policy=TaskPolicy(max_retries=3),
    ),
    TaskType.COMMIT: TaskDefinition(
        category=TaskType.category(TaskType.COMMIT),
        description=TaskType.description_for(TaskType.COMMIT),
        policy=TaskPolicy(requires_review=True, max_retries=1),
    ),
    TaskType.PUSH: TaskDefinition(
        category=TaskType.category(TaskType.PUSH),
        description=TaskType.description_for(TaskType.PUSH),
        policy=TaskPolicy(requires_permission=True, max_retries=1),
    ),
    TaskType.RUN_COMMAND: TaskDefinition(
        category=TaskType.category(TaskType.RUN_COMMAND),
        description=TaskType.description_for(TaskType.RUN_COMMAND),
        policy=TaskPolicy(requires_permission=True, max_retries=3),
    ),
    TaskType.REQUEST_PERMISSION: TaskDefinition(
        category=TaskType.category(TaskType.REQUEST_PERMISSION),
        description=TaskType.description_for(TaskType.REQUEST_PERMISSION),
        policy=TaskPolicy(auto_execute=False, max_retries=1),
    ),
    TaskType.REQUEST_INFORMATION: TaskDefinition(
        category=TaskType.category(TaskType.REQUEST_INFORMATION),
        description=TaskType.description_for(TaskType.REQUEST_INFORMATION),
        policy=TaskPolicy(auto_execute=False, max_retries=1),
    ),
    TaskType.REQUEST_CONFIRMATION: TaskDefinition(
        category=TaskType.category(TaskType.REQUEST_CONFIRMATION),
        description=TaskType.description_for(TaskType.REQUEST_CONFIRMATION),
        policy=TaskPolicy(auto_execute=False, max_retries=1),
    ),
}

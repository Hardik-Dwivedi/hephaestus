import asyncio

from src.workspace.workspace import Workspace
from src.workspace.task import TaskType
from src.models.response_schema import ResponseSchema

def build_workspace_config():
    return {
        "name": "test_workspace",
        "repositories": [],
        "tools": [
            "read_file",
            "write_file",
            "list_directory",
            "ask_user",
        ],
        "memory": {},
        "task_definitions": {
            "plan": {
                "category": "planning",
                "description": "Create an initial plan.",
                "agent_role": "planner",
                "policy": {
                    "requires_review": False,
                    "requires_permission": False,
                    "auto_execute": True,
                    "max_retries": 3,
                },
            },
            "write_code": {
                "category": "coding",
                "description": "Implement the requested change.",
                "agent_role": "coder",
                "policy": {
                    "requires_review": False,
                    "requires_permission": False,
                    "auto_execute": True,
                    "max_retries": 3,
                },
            },
            "conclude": {
                "category": "verification",
                "description": "Finalize the task and summarize the outcome.",
                "agent_role": "coder",
                "policy": {
                    "requires_review": False,
                    "requires_permission": False,
                    "auto_execute": True,
                    "max_retries": 3,
                },
            },
            "review": {
                "category": "verification",
                "description": "Review the contents provided.",
                "agent_role": "reviewer",
                "policy": {
                    "requires_review": True,
                    "requires_permission": False,
                    "auto_execute": True,
                    "max_retries": 2,
                },
            }
        },
        "agents": [
            {
                "role": "planner",
                "model": {
                    "provider": "mock",
                    "model": "mock-model",
                },
                "tools": [
                    "list_directory",
                    "ask_user",
                ],
            },
            {
                "role": "coder",
                "model": {
                    "provider": "mock",
                    "model": "mock-model",
                },
                "tools": [
                    "read_file",
                    "write_file",
                ],
            },
            {
                "role": "reviewer",
                "model": {
                    "provider": "mock",
                    "model": "mock-model",
                },
                "tools": [
                    "read_file",
                    "write_file",
                ],
            },
        ],
    }

def test_multiple_actions_execute_independently():
    workspace = Workspace.build_from_config(build_workspace_config())

    interpreter_model = workspace._orchestrator._interpreter._model
    interpreter_model.push_response(
        ResponseSchema(
            objective="Plan the implementation.",
            context={"command": "Create hello.py"},
            task_type=TaskType.PLAN,
            summary="Interpreted user command.",
        )
    )
    interpreter_model.push_response(
        ResponseSchema(
            objective="Review the database file.",
            context={"command": "Review database interface."},
            task_type=TaskType.PLAN,
            summary="Interpreted user command."
        )
    )

    planner = next(agent for agent in workspace.agents.values() if agent.role == "planner")
    planner._model.push_response(
        ResponseSchema(
            objective="Write hello.py",
            context={"filename": "hello.py"},
            task_type=TaskType.WRITE_CODE,
            summary="Planner delegated implementation.",
        )
    )
    planner._model.push_response(
        ResponseSchema(
            objective= "Review current code",
            context={"filepath": "/app/db_interface.py"},
            task_type=TaskType.REVIEW,
            summary="Planner requested code review."
        )
    )

    coder = next(agent for agent in workspace.agents.values() if agent.role == "coder")
    coder._model.push_response(
        ResponseSchema(
            objective="",
            context={},
            task_type=TaskType.CONCLUDE,
            summary="hello.py written.",
        )
    )

    reviewer = next(agent for agent in workspace.agents.values() if agent.role == "reviewer")
    reviewer._model.push_response(
        ResponseSchema(
            objective="",
            context={},
            task_type=TaskType.CONCLUDE,
            summary="Review complete. No issues found."
        )
    )

    orchestrator = workspace._orchestrator

    async def run_flow():
        runner = asyncio.create_task(orchestrator.run())
        try:
            action1 = asyncio.create_task(orchestrator.init_action("Create hello.py"))
            action2 = asyncio.create_task(orchestrator.init_action("Review db_interface.py"))

            await asyncio.gather(action1, action2)
            
            assert len(workspace.memory.action_logs) == 2

            for _ in range(100):
                if all(
                    action.end_timestamp is not None
                    for action in workspace.memory.action_logs.values()
                ):
                    break
                await asyncio.sleep(0.01)
            else:
                raise AssertionError("Actions did not complete.")
            
            for action in workspace.memory.action_logs.values():
                assert action.end_timestamp is not None

            summaries = {action.summary for action in workspace.memory.action_logs.values()}

            assert "\n".join([
                "Interpreted user command.",
                "Planner delegated implementation.",
                "hello.py written.",
            ]) in summaries

            assert "\n".join([
                "Interpreted user command.",
                "Planner requested code review.",
                "Review complete. No issues found.",
            ]) in summaries

            assert interpreter_model.queued_response_count == 0
            assert planner._model.queued_response_count == 0
            assert coder._model.queued_response_count == 0
            assert reviewer._model.queued_response_count == 0

        finally:
            runner.cancel()
            await asyncio.gather(runner, return_exceptions=True)
            for agent_task in getattr(orchestrator, "_agent_tasks", []):
                agent_task.cancel()
            await asyncio.gather(*getattr(orchestrator, "_agent_tasks", []), return_exceptions=True)
    asyncio.run(run_flow())


import asyncio

from src.workspace.workspace import Workspace
from src.models.response_schema import ResponseSchema
from src.workspace.task import TaskType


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
        ],
    }


def test_integration_mock_models_flow():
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

    planner = next(agent for agent in workspace.agents.values() if agent.role == "planner")
    planner._model.push_response(
        ResponseSchema(
            objective="Write hello.py",
            context={"filename": "hello.py"},
            task_type=TaskType.WRITE_CODE,
            summary="Planner delegated implementation.",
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

    orchestrator = workspace._orchestrator

    async def run_flow():
        runner = asyncio.create_task(orchestrator.run())
        try:
            await orchestrator.init_action("Create hello.py")

            for _ in range(100):
                if len(workspace.memory.action_logs) == 1:
                    action = next(iter(workspace.memory.action_logs.values()))
                    if action.end_timestamp is not None:
                        break
                await asyncio.sleep(0.01)
            else:
                raise AssertionError("Integration workflow did not complete in time.")

            action = next(iter(workspace.memory.action_logs.values()))
            assert action.end_timestamp is not None
            assert action.summary == "\n".join([
                "Interpreted user command.",
                "Planner delegated implementation.",
                "hello.py written.",
            ])
            assert interpreter_model.queued_response_count == 0
            assert planner._model.queued_response_count == 0
            assert coder._model.queued_response_count == 0
        finally:
            runner.cancel()
            await asyncio.gather(runner, return_exceptions=True)
            for agent_task in getattr(orchestrator, "_agent_tasks", []):
                agent_task.cancel()
            await asyncio.gather(*getattr(orchestrator, "_agent_tasks", []), return_exceptions=True)

    asyncio.run(run_flow())

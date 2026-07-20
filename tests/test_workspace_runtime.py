import asyncio
import sys
from pathlib import Path

from models.factory import ModelFactory
from models.response_schema import ResponseSchema
from tasks.definition import TaskType


def _workspace_config(root_dir: str) -> dict:
    return {
        "name": "runtime-test",
        "root_dir": root_dir,
        "repositories": [],
        "interpreter": {
            "provider": "ollama",
            "model": "qwen3:1.7b",
        },
        "agents": [
            {
                "role": "planner",
                "model": {
                    "provider": "ollama",
                    "model": "qwen3:1.7b",
                },
                "tools": ["list_directory", "ask_user"],
            },
            {
                "role": "coder",
                "model": {
                    "provider": "ollama",
                    "model": "qwen3:1.7b",
                },
                "tools": ["read_file", "write_file"],
            },
            {
                "role": "reviewer",
                "model": {
                    "provider": "ollama",
                    "model": "qwen3:1.7b",
                },
                "tools": ["read_file", "list_directory"],
            },
        ],
        "tools": ["read_file", "write_file", "list_directory", "ask_user"],
        "tasks": [
            {"type": "plan"},
            {
                "type": "write_code",
                "policy": {
                    "requires_review": False,
                    "requires_permission": False,
                    "auto_execute": True,
                    "max_retries": 2,
                },
            },
            {
                "type": "review",
                "policy": {
                    "requires_review": False,
                    "requires_permission": False,
                    "auto_execute": True,
                    "max_retries": 2,
                },
            },
            {"type": "conclude"},
        ],
    }


def test_workspace_runtime_runs_tasks_with_gemini_config():

    # Make tool lookup and task catalog description compatible with current runtime wiring.
    from tasks.task import TaskCatalog
    from workspace.runtime import WorkspaceRuntime
    from workspace.workspace import Workspace

    original_build_from_config = TaskCatalog.build_from_config
    workspace = Workspace.build_from_config(_workspace_config("/workspace"))
    runtime = WorkspaceRuntime(workspace)

    # print(workspace.task_catalog.description)
    async def run_flow():
        await runtime.start()

        try:
            await runtime.workspace.orchestrator.init_action(
                "Plan how to build a simple To-Do app in python."
            )

            await asyncio.sleep(8)

            print(workspace.memory.generate_log())

        finally:
            await runtime.stop()

    try:
        asyncio.run(run_flow())
    finally:
        print("Test completed.")

test_workspace_runtime_runs_tasks_with_gemini_config()

# print(ResponseSchema.model_json_schema())
import pytest

from workspace.workspace import Workspace


@pytest.fixture
def workspace_config():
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
        "task_definitions": {},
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


def test_workspace_build(workspace_config):
    workspace = Workspace.build_from_config(workspace_config)

    # Workspace exists
    assert workspace is not None
    assert workspace.name == "test_workspace"

    # Orchestrator exists
    assert workspace._orchestrator is not None

    # Back reference established
    assert workspace._orchestrator._workspace is workspace

    # Proposal queue exists
    assert workspace._orchestrator.proposal_queue is not None

    # Workspace tools created
    assert len(workspace.tools) == 4

    # Agents created
    assert len(workspace.agents) == 2

    for agent in workspace.agents.values():

        # Publisher attached
        assert agent._publisher is not None

        # Publisher connected to orchestrator queue
        assert (
            agent._publisher._queue
            is workspace._orchestrator.proposal_queue
        )

        # Every declared tool is available in the workspace
        for tool_name in agent._tool_descriptions:
            assert tool_name in workspace.tools

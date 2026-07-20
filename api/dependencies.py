"""Dependency injection and application lifecycle management."""
import json
import asyncio
from pathlib import Path
from typing import Optional

from workspace.workspace import Workspace
from workspace.runtime import WorkspaceRuntime
from statestore.file_state_store import FileStateStore

# Singleton instance
_runtime_instance: Optional[WorkspaceRuntime] = None


class RuntimeDependencies:
    
    @staticmethod
    def get_runtime() -> WorkspaceRuntime:
        global _runtime_instance
        if _runtime_instance is None:
            raise RuntimeError(
                "Runtime not initialized. Call initialize_runtime() during startup."
            )
        return _runtime_instance
    
    @staticmethod
    def initialize_runtime(
        workspace_root: str = "/workspace",
        config_path: str = "/workspace/config.json",
        state_dir: str = "/workspace/state",
    ) -> WorkspaceRuntime:

        global _runtime_instance
        
        if _runtime_instance is not None:
            return _runtime_instance
        
        config_path_obj = Path(config_path)
        if not config_path_obj.exists():
            raise FileNotFoundError(
                f"Configuration file not found at {config_path}. "
                "Ensure the workspace volume is properly mounted."
            )
        
        try:
            with open(config_path_obj, "r") as f:
                config_dict = json.load(f)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in config.json: {e}")
        
        try:
            workspace = Workspace.build_from_config(config_dict)
        except Exception as e:
            raise ValueError(f"Failed to build workspace from config: {e}")
        
        state_store = FileStateStore(root=state_dir, filename="workspace_snapshot.json")
        
        _runtime_instance = WorkspaceRuntime(
            workspace=workspace,
            statestore=state_store,
        )
        
        if state_store.exists():
            try:
                snapshot = state_store.load()
                workspace.restore(snapshot)
            except Exception as e:
                raise RuntimeError(
                    f"Failed to restore workspace from snapshot: {e}"
                )
        
        return _runtime_instance
    
    @staticmethod
    def reset_runtime() -> None:
        global _runtime_instance
        _runtime_instance = None


async def get_runtime() -> WorkspaceRuntime:

    return RuntimeDependencies.get_runtime()

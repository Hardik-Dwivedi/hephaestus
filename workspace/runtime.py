import asyncio
from enum import Enum, auto
from typing import Optional
import json

from orchestrator.orchestrator import Orchestrator
from workspace.workspace import Workspace
from statestore.base import StateStore
from statestore.file_state_store import FileStateStore

class RuntimeStatus(Enum):
    IDLE = auto()
    STARTING = auto()
    RUNNING = auto()
    PAUSING = auto()
    PAUSED = auto()
    STOPPING = auto()
    STOPPED = auto()

def load_config():
    with open("config.json", "r") as f:
        config = json.load(f)

    return config

class WorkspaceRuntime:
    def __init__(
        self,
        workspace: Workspace,
        statestore: StateStore = None,
        orchestrator: Optional[Orchestrator] = None
    ):
        self.workspace = workspace
        self.orchestrator = orchestrator or workspace.orchestrator

        self._task: asyncio.Task | None = None
        self.status = RuntimeStatus.IDLE

        self._checkpoint = None
        self.statestore: StateStore = statestore or FileStateStore(workspace.root_dir)


    async def start(self):
        """Starts the workspace """

        if self.status in (RuntimeStatus.STARTING, RuntimeStatus.RUNNING):
            return self._task

        if self.status is RuntimeStatus.PAUSED:
            raise RuntimeError(
                "Workspace is paused. Call resume() instead."
            )

        self.status = RuntimeStatus.STARTING

        self._task = asyncio.create_task(self.orchestrator.run())

        self.status = RuntimeStatus.RUNNING

        return self._task

    async def stop(self):
        """Gracefully stops execution."""

        if self._task is None:
            self.status = RuntimeStatus.STOPPED
            return

        self.status = RuntimeStatus.STOPPING

        await self.orchestrator.stop()

        if not self._task.done():
            self._task.cancel()

        try:
            await self._task
        except asyncio.CancelledError:
            pass

        self._task = None
        self.status = RuntimeStatus.STOPPED

    async def pause(self):
        """Pause execution and return a checkpoint."""

        if self.status is not RuntimeStatus.RUNNING:
            return None

        self.status = RuntimeStatus.PAUSING

        self._checkpoint = self.orchestrator.snapshot()

        await self.orchestrator.stop()

        if not self._task.done():
            self._task.cancel()

        try:
            await self._task
        except asyncio.CancelledError:
            pass

        self._task = None
        self.status = RuntimeStatus.PAUSED


    async def resume(self):
        """Resume from a previously created checkpoint."""

        if self.status is not RuntimeStatus.PAUSED:
            raise RuntimeError("Workspace is not paused.")

        if self._checkpoint is None:
            raise RuntimeError(f"Workspace cannot resume. No checkpoint discovered.")
        
        self.orchestrator.restore(self._checkpoint)
        self._checkpoint = None

        self.status = RuntimeStatus.STARTING

        self._task = asyncio.create_task(self.orchestrator.run())

        self.status = RuntimeStatus.RUNNING
        return self._task

    async def wait(self):
        if self._task is not None:
            await self._task
            self._task = None
            self.status = RuntimeStatus.STOPPED

    def snapshot(self) -> dict:
        """Return a persistable snapshot."""

        return self.workspace.snapshot()

    @classmethod
    def from_snapshot(cls) -> "WorkspaceRuntime":
        """
        Construct a new runtime from a persisted snapshot.
        """

        config = load_config()

        workspace = Workspace.build_from_config(config)
        runtime = cls(
            workspace=workspace,
            statestore=FileStateStore(workspace.root_dir),
        )

        if runtime.statestore.exists():
            checkpoint = runtime.statestore.load()
            workspace.restore(checkpoint)

        runtime.status = RuntimeStatus.IDLE

        return runtime
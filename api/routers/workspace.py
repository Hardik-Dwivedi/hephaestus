"""Workspace state and command submission endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status as http_status
from workspace.runtime import WorkspaceRuntime, RuntimeStatus
from api.dependencies import get_runtime
from api.schemas.command import CommandRequest
from api.schemas.responses import (
    SuccessResponse,
    SnapshotResponse,
    MemoryResponse,
    ErrorResponse,
)

router = APIRouter(prefix="/api/v1", tags=["workspace"])


@router.post(
    "/command",
    response_model=SuccessResponse,
    status_code=http_status.HTTP_202_ACCEPTED,
    responses={
        400: {"model": ErrorResponse, "description": "Invalid command"},
        500: {"model": ErrorResponse, "description": "Failed to submit command"},
    },
)
async def submit_command(
    request: CommandRequest,
    runtime: WorkspaceRuntime = Depends(get_runtime),
) -> SuccessResponse:

    try:
        if not request.command or not request.command.strip():
            raise HTTPException(
                status_code=http_status.HTTP_400_BAD_REQUEST,
                detail="Command cannot be empty",
            )

        if runtime.status is RuntimeStatus.PAUSED:
            raise HTTPException(
                status_code=http_status.HTTP_409_CONFLICT,
                detail="Runtime is paused. Resume it before submitting a command.",
            )

        if runtime.status in (RuntimeStatus.IDLE, RuntimeStatus.STOPPED):
            await runtime.start()
        
        # Submit command to workspace
        await runtime.workspace.orchestrator.init_action(request.command)
        
        return SuccessResponse(
            success=True,
            message=f"Command accepted and runtime is running: {request.command[:100]}...",
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to submit command: {str(e)}",
        )


@router.post(
    "/snapshot",
    response_model=SuccessResponse,
    status_code=http_status.HTTP_200_OK,
    responses={
        500: {"model": ErrorResponse, "description": "Failed to persist snapshot"},
    },
)
async def persist_snapshot(
    runtime: WorkspaceRuntime = Depends(get_runtime),
) -> SuccessResponse:

    try:
        snapshot_data = runtime.snapshot()
        runtime.statestore.save(snapshot_data)
        
        return SuccessResponse(
            success=True,
            message="Workspace snapshot persisted successfully",
        )
    except Exception as e:
        raise HTTPException(
            status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to persist snapshot: {str(e)}",
        )


@router.get(
    "/snapshot",
    response_model=SnapshotResponse,
    status_code=http_status.HTTP_200_OK,
    responses={
        500: {"model": ErrorResponse, "description": "Failed to generate snapshot"},
    },
)
async def get_snapshot(
    runtime: WorkspaceRuntime = Depends(get_runtime),
) -> SnapshotResponse:

    try:
        snapshot_data = runtime.snapshot()
        
        return SnapshotResponse(snapshot=snapshot_data)
    except Exception as e:
        raise HTTPException(
            status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate snapshot: {str(e)}",
        )


@router.get(
    "/memory",
    response_model=MemoryResponse,
    status_code=http_status.HTTP_200_OK,
    responses={
        500: {"model": ErrorResponse, "description": "Failed to serialize memory"},
    },
)
async def get_memory(
    runtime: WorkspaceRuntime = Depends(get_runtime),
) -> MemoryResponse:

    try:
        # Serialize memory for response
        memory_data = runtime.workspace.memory.generate_log()
        
        return MemoryResponse(memory=memory_data)
    except Exception as e:
        raise HTTPException(
            status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to serialize memory: {str(e)}",
        )

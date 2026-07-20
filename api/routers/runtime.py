"""Runtime lifecycle management endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status as http_status
from workspace.runtime import WorkspaceRuntime, RuntimeStatus
from api.dependencies import get_runtime
from api.schemas.responses import SuccessResponse, ErrorResponse

router = APIRouter(prefix="/api/v1", tags=["runtime"])


@router.post(
    "/start",
    response_model=SuccessResponse,
    status_code=http_status.HTTP_200_OK,
    responses={
        409: {"model": ErrorResponse, "description": "Runtime already running or in invalid state"},
        500: {"model": ErrorResponse, "description": "Failed to start runtime"},
    },
)
async def start_runtime(runtime: WorkspaceRuntime = Depends(get_runtime)) -> SuccessResponse:

    try:
        if runtime.status == RuntimeStatus.RUNNING:
            raise HTTPException(
                status_code=http_status.HTTP_409_CONFLICT,
                detail="Runtime is already running",
            )
        
        if runtime.status == RuntimeStatus.PAUSED:
            raise HTTPException(
                status_code=http_status.HTTP_409_CONFLICT,
                detail="Runtime is paused. Use /resume to resume execution.",
            )
        
        if runtime.status not in (RuntimeStatus.IDLE, RuntimeStatus.STOPPED):
            raise HTTPException(
                status_code=http_status.HTTP_409_CONFLICT,
                detail=f"Cannot start runtime in {runtime.status.name} state",
            )
        
        # Start the runtime (non-blocking)
        await runtime.start()
        
        return SuccessResponse(
            success=True,
            message=f"Runtime started successfully. Status: {runtime.status.name}",
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to start runtime: {str(e)}",
        )


@router.post(
    "/pause",
    response_model=SuccessResponse,
    status_code=http_status.HTTP_200_OK,
    responses={
        409: {"model": ErrorResponse, "description": "Runtime not running"},
        500: {"model": ErrorResponse, "description": "Failed to pause runtime"},
    },
)
async def pause_runtime(runtime: WorkspaceRuntime = Depends(get_runtime)) -> SuccessResponse:

    try:
        if runtime.status != RuntimeStatus.RUNNING:
            raise HTTPException(
                status_code=http_status.HTTP_409_CONFLICT,
                detail=f"Cannot pause runtime in {runtime.status.name} state. Runtime must be running.",
            )
        
        # Pause the runtime (creates checkpoint)
        await runtime.pause()
        
        return SuccessResponse(
            success=True,
            message=f"Runtime paused successfully. Status: {runtime.status.name}",
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to pause runtime: {str(e)}",
        )


@router.post(
    "/resume",
    response_model=SuccessResponse,
    status_code=http_status.HTTP_200_OK,
    responses={
        409: {"model": ErrorResponse, "description": "Runtime not paused or no checkpoint available"},
        500: {"model": ErrorResponse, "description": "Failed to resume runtime"},
    },
)
async def resume_runtime(runtime: WorkspaceRuntime = Depends(get_runtime)) -> SuccessResponse:

    try:
        if runtime.status != RuntimeStatus.PAUSED:
            raise HTTPException(
                status_code=http_status.HTTP_409_CONFLICT,
                detail=f"Runtime is not paused. Cannot resume. Current state: {runtime.status.name}",
            )
        
        if runtime._checkpoint is None:
            raise HTTPException(
                status_code=http_status.HTTP_409_CONFLICT,
                detail="No checkpoint available for resumption",
            )
        
        # Resume the runtime
        await runtime.resume()
        
        return SuccessResponse(
            success=True,
            message=f"Runtime resumed successfully. Status: {runtime.status.name}",
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to resume runtime: {str(e)}",
        )


@router.post(
    "/stop",
    response_model=SuccessResponse,
    status_code=http_status.HTTP_200_OK,
    responses={
        500: {"model": ErrorResponse, "description": "Failed to stop runtime"},
    },
)
async def stop_runtime(runtime: WorkspaceRuntime = Depends(get_runtime)) -> SuccessResponse:

    try:
        # Persist snapshot before stopping
        snapshot_data = runtime.snapshot()
        runtime.statestore.save(snapshot_data)
        
        # Stop the runtime
        await runtime.stop()
        
        return SuccessResponse(
            success=True,
            message=f"Runtime stopped successfully. Snapshot persisted. Status: {runtime.status.name}",
        )
    except Exception as e:
        raise HTTPException(
            status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to stop runtime: {str(e)}",
        )

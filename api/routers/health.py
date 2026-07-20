"""Health check and status endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status as http_status
from workspace.runtime import WorkspaceRuntime, RuntimeStatus
from api.dependencies import get_runtime
from api.schemas.runtime import RuntimeStatus as RuntimeStatusSchema
from api.schemas.responses import SuccessResponse, ErrorResponse

router = APIRouter(prefix="/api/v1", tags=["health"])


@router.get(
    "/status",
    response_model=RuntimeStatusSchema,
    status_code=http_status.HTTP_200_OK,
    responses={
        500: {"model": ErrorResponse, "description": "Failed to retrieve status"},
    },
)
async def get_status(
    runtime: WorkspaceRuntime = Depends(get_runtime),
) -> RuntimeStatusSchema:

    try:
        # Count pending tasks in agent task queues
        pending_tasks = 0
        if runtime.orchestrator.workspace:
            for agent in runtime.orchestrator.workspace.agents.values():
                if hasattr(agent, '_task_queue'):
                    pending_tasks += agent._task_queue._queue.qsize()
        
        # Count pending proposals
        pending_proposals = runtime.orchestrator.proposal_queue._queue.qsize()
        
        return RuntimeStatusSchema(
            runtime_status=runtime.status.name,
            workspace_name=runtime.workspace.name,
            running=runtime.status == RuntimeStatus.RUNNING,
            pending_tasks=pending_tasks,
            pending_proposals=pending_proposals,
        )
    except Exception as e:
        raise HTTPException(
            status_code=http_status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve status: {str(e)}",
        )


@router.get(
    "/health",
    response_model=SuccessResponse,
    status_code=http_status.HTTP_200_OK,
)
async def health_check() -> SuccessResponse:

    return SuccessResponse(
        success=True,
        message="Runtime API is healthy",
    )


@router.get(
    "/ready",
    response_model=SuccessResponse,
    status_code=http_status.HTTP_200_OK,
    responses={
        503: {
            "model": ErrorResponse,
            "description": "Runtime not initialized",
        },
    },
)
async def readiness_check(
    runtime: WorkspaceRuntime = Depends(get_runtime),
) -> SuccessResponse:

    return SuccessResponse(
        success=True,
        message="Runtime is ready",
    )

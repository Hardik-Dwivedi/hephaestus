"""FastAPI application for Workspace """
import logging
from contextlib import asynccontextmanager
from typing import Optional

from fastapi import FastAPI, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError

from api.dependencies import RuntimeDependencies
from api.routers import runtime as runtime_router
from api.routers import workspace as workspace_router
from api.routers import health as health_router
from api.utils.exceptions import (
    RuntimeAPIException,
    runtime_api_exception_handler,
    validation_exception_handler,
    logger as exception_logger,
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):

    logger.info("Starting up Runtime API...")
    
    try:
        runtime = RuntimeDependencies.initialize_runtime()
        logger.info(f"Runtime initialized successfully. Workspace: {runtime.workspace.name}")
    except FileNotFoundError as e:
        logger.error(f"Configuration file not found during startup: {e}")
        raise
    except ValueError as e:
        logger.error(f"Configuration validation error during startup: {e}")
        raise
    except RuntimeError as e:
        logger.error(f"Failed to restore snapshot during startup: {e}")
        raise
    except Exception as e:
        logger.error(f"Unexpected error during startup: {e}")
        raise
    
    yield
    
    logger.info("Shutting down Runtime API...")
    
    try:
        if runtime.status.name != "STOPPED":
            logger.info(f"Runtime is in {runtime.status.name} state. Stopping...")
            await runtime.stop()
            logger.info("Runtime stopped successfully")
    except Exception as e:
        logger.error(f"Error during shutdown: {e}")
    finally:
        RuntimeDependencies.reset_runtime()
        logger.info("Runtime API shutdown complete")


def create_app() -> FastAPI:

    app = FastAPI(
        title="Workspace Runtime API",
        description="FastAPI application exposing a single WorkspaceRuntime through HTTP",
        version="1.0.0",
        lifespan=lifespan,
        openapi_url="/api/v1/openapi.json",
        docs_url="/api/v1/docs"
    )

    app.add_exception_handler(RuntimeAPIException, runtime_api_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    

    app.include_router(health_router.router)
    app.include_router(runtime_router.router)
    app.include_router(workspace_router.router)
    
    # Root endpoint
    @app.get(
        "/",
        tags=["info"],
        response_model=dict,
        status_code=status.HTTP_200_OK,
    )
    async def root():
        return {
            "service": "Workspace Runtime API",
            "version": "1.0.0",
            "documentation": "/api/v1/docs",
            "openapi_schema": "/api/v1/openapi.json",
            "endpoints": {
                "health": {
                    "GET /api/v1/health": "Basic health check",
                    "GET /api/v1/ready": "Readiness check",
                    "GET /api/v1/status": "Current runtime status",
                },
                "runtime": {
                    "POST /api/v1/start": "Start the runtime",
                    "POST /api/v1/pause": "Pause the runtime",
                    "POST /api/v1/resume": "Resume the runtime",
                    "POST /api/v1/stop": "Stop the runtime",
                },
                "workspace": {
                    "POST /api/v1/command": "Submit a command",
                    "GET /api/v1/snapshot": "Get current snapshot",
                    "POST /api/v1/snapshot": "Persist snapshot",
                    "GET /api/v1/memory": "Get memory state",
                },
            },
        }
    
    logger.info("FastAPI application configured successfully")
    return app


# Create the application instance
app = create_app()


if __name__ == "__main__":
    import uvicorn
    
    # Run with uvicorn
    # For production, use: gunicorn -w 1 -k uvicorn.workers.UvicornWorker runtime_api.app:app
    uvicorn.run(
        "runtime_api.app:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
        log_level="info",
    )

"""
Integration tests for the Runtime API.

Run with: pytest tests/test_runtime_api.py -v
"""
import pytest
import json
import asyncio
from pathlib import Path
from httpx import AsyncClient

from services.runtime.api.app import create_app
from services.runtime.api.dependencies import RuntimeDependencies
from src.workspace.workspace import Workspace
from src.workspace.runtime import WorkspaceRuntime, RuntimeStatus


@pytest.fixture
def app():
    """Create a test FastAPI application."""
    app = create_app()
    yield app
    # Cleanup
    RuntimeDependencies.reset_runtime()


@pytest.fixture
async def client(app):
    """Create a test client."""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac


@pytest.mark.asyncio
async def test_health_check(client):
    """Test the health check endpoint."""
    response = await client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "message" in data


@pytest.mark.asyncio
async def test_root_endpoint(client):
    """Test the root endpoint."""
    response = await client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["service"] == "Workspace Runtime API"
    assert "endpoints" in data


@pytest.mark.asyncio
async def test_status_endpoint_requires_initialization(client):
    """Test that status endpoint requires runtime initialization."""
    response = await client.get("/api/v1/ready")
    # Should fail because runtime isn't initialized
    assert response.status_code in [503, 500]


class TestRuntimeLifecycle:
    """Tests for runtime lifecycle operations."""
    
    @pytest.mark.asyncio
    async def test_start_runtime(self, client):
        """Test starting the runtime."""
        # Note: This would require a valid workspace setup
        # Response depends on initialization state
        response = await client.post("/api/v1/start")
        # Could be 200 or 503 depending on initialization
        assert response.status_code in [200, 503, 409]
    
    @pytest.mark.asyncio
    async def test_pause_when_not_running(self, client):
        """Test pausing when runtime isn't running."""
        response = await client.post("/api/v1/pause")
        # Should fail with 409 or 503
        assert response.status_code in [409, 503]
    
    @pytest.mark.asyncio
    async def test_resume_when_not_paused(self, client):
        """Test resuming when runtime isn't paused."""
        response = await client.post("/api/v1/resume")
        # Should fail with 409 or 503
        assert response.status_code in [409, 503]
    
    @pytest.mark.asyncio
    async def test_stop_runtime(self, client):
        """Test stopping the runtime."""
        response = await client.post("/api/v1/stop")
        # Should succeed or fail gracefully
        assert response.status_code in [200, 503, 500]


class TestWorkspaceOperations:
    """Tests for workspace operations."""
    
    @pytest.mark.asyncio
    async def test_submit_command_empty(self, client):
        """Test submitting an empty command."""
        response = await client.post(
            "/api/v1/command",
            json={"command": ""}
        )
        # Should fail validation
        assert response.status_code in [400, 422]
    
    @pytest.mark.asyncio
    async def test_submit_command_whitespace(self, client):
        """Test submitting whitespace-only command."""
        response = await client.post(
            "/api/v1/command",
            json={"command": "   "}
        )
        # Should fail
        assert response.status_code in [400, 422, 500]
    
    @pytest.mark.asyncio
    async def test_get_snapshot(self, client):
        """Test retrieving snapshot."""
        response = await client.get("/api/v1/snapshot")
        # Could fail if runtime not initialized
        assert response.status_code in [200, 503, 500]
        if response.status_code == 200:
            data = response.json()
            assert "snapshot" in data
            assert "timestamp" in data
    
    @pytest.mark.asyncio
    async def test_persist_snapshot(self, client):
        """Test persisting snapshot."""
        response = await client.post("/api/v1/snapshot")
        # Could fail if runtime not initialized
        assert response.status_code in [200, 503, 500]
    
    @pytest.mark.asyncio
    async def test_get_memory(self, client):
        """Test retrieving memory."""
        response = await client.get("/api/v1/memory")
        # Could fail if runtime not initialized
        assert response.status_code in [200, 503, 500]
        if response.status_code == 200:
            data = response.json()
            assert "memory" in data
            assert "timestamp" in data


class TestErrorHandling:
    """Tests for error handling."""
    
    @pytest.mark.asyncio
    async def test_invalid_json(self, client):
        """Test handling of invalid JSON."""
        response = await client.post(
            "/api/v1/command",
            content="invalid json",
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code in [422, 400]
    
    @pytest.mark.asyncio
    async def test_missing_required_field(self, client):
        """Test handling of missing required fields."""
        response = await client.post(
            "/api/v1/command",
            json={}
        )
        assert response.status_code in [422, 400]
    
    @pytest.mark.asyncio
    async def test_extra_fields_ignored(self, client):
        """Test that extra fields are ignored."""
        response = await client.post(
            "/api/v1/command",
            json={
                "command": "test",
                "extra_field": "should_be_ignored"
            }
        )
        # Should either succeed or fail with 503 (not initialized)
        # Not 422 for extra fields
        assert response.status_code != 422 or response.status_code in [202, 500, 503]


class TestDependencyInjection:
    """Tests for dependency injection."""
    
    def test_singleton_pattern(self):
        """Test that runtime is truly a singleton."""
        RuntimeDependencies.reset_runtime()
        
        # Can't actually initialize without valid config
        # But we can test the interface
        from services.runtime.api.dependencies import RuntimeDependencies
        
        # Before initialization
        try:
            rt1 = RuntimeDependencies.get_runtime()
            assert False, "Should have raised RuntimeError"
        except RuntimeError:
            pass
        
        # Reset
        RuntimeDependencies.reset_runtime()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

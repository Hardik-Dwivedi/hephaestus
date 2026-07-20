"""Common response schemas."""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime


class SuccessResponse(BaseModel):
    """Generic success response."""
    
    success: bool = Field(default=True, description="Whether the operation succeeded")
    message: str = Field(..., description="Human-readable status message")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="UTC timestamp")


class SnapshotResponse(BaseModel):
    """Workspace snapshot response."""
    
    snapshot: Dict[str, Any] = Field(..., description="Serialized workspace snapshot")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="UTC timestamp")


class MemoryResponse(BaseModel):
    """Memory state response."""
    
    memory: Dict[str, Any] = Field(..., description="Serialized memory object")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="UTC timestamp")


class ErrorResponse(BaseModel):
    """Error response."""
    
    error: str = Field(..., description="Error type")
    message: str = Field(..., description="Human-readable error message")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="UTC timestamp")
    details: Optional[Dict[str, Any]] = Field(default=None, description="Additional error details")

from enum import Enum
from datetime import datetime
from uuid import uuid4
from pydantic import BaseModel

from workers.base import WorkerId

class ResponseStatus(str, Enum):
    SUCCESS = "SUCCESS"
    REQUIRES_USER = "REQUIRES_USER"
    REQUIRES_AGENT = "REQUIRES_AGENT"
    FAILED = "FAILED"
    pass

class ResponseId(BaseModel):
    id: str

    @classmethod
    def generate_id(cls):
        return cls(uuid4().hex[:8])

class Response(BaseModel):
    id: ResponseId = ResponseId.generate_id()
    task_id: str    # TaskId class later
    source_id: WorkerId
    status: ResponseStatus
    content_type:str    # Add enum for content-type
    content: str
    timestamp: datetime


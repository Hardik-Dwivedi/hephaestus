from pydantic import BaseModel

class ModelConfig(BaseModel):
    model: str
    provider: str

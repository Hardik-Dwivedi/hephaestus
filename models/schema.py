from pydantic import BaseModel

class ModelConfig(BaseModel):
    model: str
    provider: str
    key: str | None = None

class GeminiConfig(ModelConfig):
    key: str
    temperature: float
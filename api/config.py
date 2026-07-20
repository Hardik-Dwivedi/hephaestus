
import os
from typing import Optional


class RuntimeConfig:

    
    # Workspace configuration
    WORKSPACE_ROOT: str = os.getenv("WORKSPACE_ROOT", "/workspace")
    CONFIG_PATH: str = os.getenv("CONFIG_PATH", "/workspace/config.json")
    STATE_DIR: str = os.getenv("STATE_DIR", "/workspace/state")
    
    # API configuration
    API_HOST: str = os.getenv("API_HOST", "0.0.0.0")
    API_PORT: int = int(os.getenv("API_PORT", 8000))
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    
    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    # CORS
    CORS_ORIGINS: list[str] = [
        origin.strip()
        for origin in os.getenv("CORS_ORIGINS", "*").split(",")
    ]
    
    @classmethod
    def validate(cls) -> None:
        if not os.path.exists(cls.CONFIG_PATH):
            raise ValueError(
                f"Configuration file not found at {cls.CONFIG_PATH}. "
                f"Ensure WORKSPACE_ROOT and CONFIG_PATH are set correctly."
            )

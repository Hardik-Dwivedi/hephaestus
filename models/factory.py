from models.base import BaseModelProvider
from models.models import GeminiProvider, MockProvider, OpenAICompatibleProvider, OllamaProvider
from models.schema import ModelConfig, GeminiConfig

class ModelFactory:

    _registry = {

    }

    @classmethod
    def register(cls, name: str, provider_cls):
        cls._registry[name] = provider_cls

    @classmethod
    def build(cls, config: ModelConfig | GeminiConfig) -> BaseModelProvider:
        if config.provider == "mock":
            key = f"{config.provider}.{config.model}"
            if key not in cls._registry:
                cls._registry[key] = MockProvider(config)

            return cls._registry[key]

        if config.provider == 'gemini':
            if config.model == "gemini-2.5-flash":
                key = f"{config.provider}.{config.model}"
                if key not in cls._registry:
                    cls._registry[key] = GeminiProvider(config)
                
                return cls._registry[key]

        if config.provider == 'openai':
            key = f"{config.provider}.{config.model}"
            if key not in cls._registry:
                cls._registry[key] = OpenAICompatibleProvider(config)
                
            return cls._registry[key]
        
        if config.provider == 'ollama':
            key = f"{config.provider}.{config.model}"
            if key not in cls._registry:
                cls._registry[key] = OllamaProvider(config)

            return cls._registry[key]
    

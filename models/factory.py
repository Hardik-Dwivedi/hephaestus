from models.base import BaseModelProvider
from models.models import MockModel
from models.schema import ModelConfig

class ModelFactory:

    _registry = {}

    @classmethod
    def register(cls, name: str, provider_cls):
        cls._registry[name] = provider_cls

    @classmethod
    def build(cls, config: ModelConfig) -> BaseModelProvider:
        if config.provider == 'mock':
            if config.model == 'mock-model':
                return MockModel()

    

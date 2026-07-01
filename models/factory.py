from models.model import BaseModelProvider
from models.schema import ModelConfig

class ModelFactory:

    _registry = {}

    @classmethod
    def register(cls, name: str, provider_cls):
        cls._registry[name] = provider_cls

    @classmethod
    def build(cls, config: ModelConfig) -> BaseModelProvider:
        pass 

    

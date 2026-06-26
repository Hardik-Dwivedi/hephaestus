from .model import BaseModelProvider

class ModelFactory:

    _registry = {}

    @classmethod
    def register(cls, name: str, provider_cls):
        cls._registry[name] = provider_cls

    @classmethod
    def create(cls, provider: str, model_name: str) -> BaseModelProvider:
       pass 

    

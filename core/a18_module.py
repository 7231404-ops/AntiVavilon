from abc import ABC, abstractmethod
from core.a18_context import A18Context

class BaseModule(ABC):
    def __init__(self, name: str, context: A18Context):
        self.name = name
        self.ctx = context
        self.bus = context.event_bus
        self.registry = context.registry

    @abstractmethod
    async def start(self):
        pass

    @abstractmethod
    async def stop(self):
        pass

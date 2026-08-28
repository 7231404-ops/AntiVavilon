from typing import Any, Dict
from core.a18_event_bus import A18EventBus
from core.a18_registry import A18Registry

class A18Context:
    def __init__(self):
        self.event_bus = A18EventBus()
        self.registry = A18Registry()
        self.state: Dict[str, Any] = {}

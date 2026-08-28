from typing import Dict, Any, Optional

class A18Registry:
    def __init__(self):
        self._services: Dict[str, Any] = {}

    def register(self, service_name: str, service_instance: Any):
        self._services[service_name] = service_instance

    def get(self, service_name: str) -> Optional[Any]:
        return self._services.get(service_name)

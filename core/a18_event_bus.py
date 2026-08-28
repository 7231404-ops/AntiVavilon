import asyncio
from typing import Callable, Awaitable, Dict, List, Any

EventHandler = Callable[[str, Any], Awaitable[None]]

class A18EventBus:
    def __init__(self):
        self._subscribers: Dict[str, List[EventHandler]] = {}

    def subscribe(self, event_type: str, handler: EventHandler):
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        if handler not in self._subscribers[event_type]:
            self._subscribers[event_type].append(handler)

    async def publish(self, event_type: str, data: Any = None):
        handlers = self._subscribers.get(event_type, [])
        if not handlers:
            return
        tasks = [self._safe_execute(h, event_type, data) for h in handlers]
        await asyncio.gather(*tasks)

    async def _safe_execute(self, handler: EventHandler, event_type: str, data: Any):
        try:
            await handler(event_type, data)
        except Exception as e:
            print(f"[EventBus Error] {event_type}: {e}")

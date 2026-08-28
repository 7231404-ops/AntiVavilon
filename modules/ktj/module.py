import asyncio
from core.a18_module import BaseModule
from core.a18_context import A18Context

class Module(BaseModule):
    def __init__(self, context: A18Context):
        super().__init__(name="ktj", context=context)

    async def start(self):
        print("[KTJ Module] Логистический контур КТЖ запущен.")
        self.registry.register("ktj_service", self)
        # Публикуем событие активности маршрутов
        await self.bus.publish("ktj:status_updated", {
            "node": "Костанай-1",
            "active_orders": 28,
            "volume_tonnes": 14500
        })

    async def stop(self):
        print("[KTJ Module] Остановка модуля KTJ.")

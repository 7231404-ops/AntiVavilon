from core.a18_module import BaseModule
from core.a18_context import A18Context

class Module(BaseModule):
    def __init__(self, context: A18Context):
        super().__init__(name="fuel", context=context)

    async def start(self):
        print("[Fuel Module] Топливный контур Mustang Депо запущен.")
        self.registry.register("fuel_service", self)
        await self.bus.publish("fuel:status_updated", {
            "depot": "Mustang Костанай",
            "fuel_liters": 85000,
            "daily_consumption": 4200
        })

    async def stop(self):
        print("[Fuel Module] Остановка модуля Fuel.")

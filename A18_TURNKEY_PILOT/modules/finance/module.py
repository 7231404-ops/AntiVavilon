from core.a18_module import BaseModule
from core.a18_context import A18Context

class Module(BaseModule):
    def __init__(self, context: A18Context):
        super().__init__(name="finance", context=context)

    async def start(self):
        print("[Finance Module] Финансовый контур расчёта ROI запущен.")
        self.registry.register("finance_service", self)
        self.bus.subscribe("ktj:status_updated", self.on_ktj_data)
        self.bus.subscribe("fuel:status_updated", self.on_fuel_data)

    async def on_ktj_data(self, event_name: str, data: dict):
        orders = data.get("active_orders", 0)
        roi = orders * 125000  # Расчёт маржинальности
        print(f"[Finance] Расчёт ROI по контуру KTJ ({data.get('node')}): {roi:,} ₸")
        await self.bus.publish("finance:roi_updated", {"sector": "KTJ", "margin_kzt": roi})

    async def on_fuel_data(self, event_name: str, data: dict):
        liters = data.get("fuel_liters", 0)
        value = liters * 240  # Оценка стоимости запасов
        print(f"[Finance] Капитализация топлива ({data.get('depot')}): {value:,} ₸")

    async def stop(self):
        print("[Finance Module] Остановка модуля Finance.")

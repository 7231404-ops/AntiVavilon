from core.a18_module import BaseModule
from core.a18_context import A18Context

class Module(BaseModule):
    def __init__(self, context: A18Context):
        super().__init__(name="executive", context=context)

    async def start(self):
        print("[Executive Module] Центр принятия решений A18 Executive активирован.")
        self.registry.register("executive_service", self)
        self.bus.subscribe("finance:roi_updated", self.on_roi_report)

    async def on_roi_report(self, event_name: str, data: dict):
        sector = data.get("sector")
        margin = data.get("margin_kzt", 0)
        print(f"[Executive Board] 🎯 Отчёт одобрен: Сектор '{sector}', чистый доход {margin:,} ₸.")

    async def stop(self):
        print("[Executive Module] Остановка модуля Executive.")

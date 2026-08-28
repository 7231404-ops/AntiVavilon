from core.a18_context import A18Context
from core.a18_loader import load_modules

class A18Kernel:
    def __init__(self):
        self.context = A18Context()
        self.modules = {}

    async def boot(self):
        print("=== A18 KERNEL BOOTSTRAP ===")
        self.modules = await load_modules(self.context)

        for name, module in self.modules.items():
            print(f"[Kernel] Запуск модуля: {name}")
            await module.start()

        print("=== A18 KERNEL READY ===")

    async def shutdown(self):
        print("\n=== A18 KERNEL SHUTDOWN ===")
        for name, module in self.modules.items():
            print(f"[Kernel] Остановка модуля: {name}")
            await module.stop()
        print("=== SHUTDOWN COMPLETE ===")

import asyncio
from core.a18_kernel import A18Kernel

async def main():
    kernel = A18Kernel()
    await kernel.boot()

    print("\n--- [A18 SYSTEMS DEMO: Сквозной цикл взаимодействия модулей] ---")
    
    # 1. Запрос в медиа-контур Visual
    await kernel.context.event_bus.publish(
        "visual:generate",
        {
            "prompt": "Отчёт по работе контуров КТЖ и Mustang Депо Костанай",
            "lang": "ru",
            "output_name": "executive_report_v2"
        }
    )

    await asyncio.sleep(3)
    await kernel.shutdown()

if __name__ == "__main__":
    asyncio.run(main())

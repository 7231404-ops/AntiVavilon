import asyncio
import signal
import sys
from core.a18_kernel import A18Kernel

async def main():
    kernel = A18Kernel()
    await kernel.boot()

    print("\n=======================================================")
    print("🚀 A18 SYSTEMS: ЯДРО ПЕРЕВЕДЕНО В РЕЖИМ 24/7 ДЕЖУРСТВА")
    print("• Шина событий: АКТИВНА")
    print("• Модули: KTJ, Fuel, Finance, Executive, Visual, TelegramBot")
    print("• Ожидание команд /video, /videokk и открыток...")
    print("=======================================================\n")

    stop_event = asyncio.Event()

    def handle_exit():
        print("\n[A18 Systems] Сигнал остановки получен. Очистка ресурсов...")
        stop_event.set()

    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, handle_exit)
        except NotImplementedError:
            pass

    try:
        await stop_event.wait()
    except (KeyboardInterrupt, SystemExit):
        pass
    finally:
        await kernel.shutdown()

if __name__ == "__main__":
    asyncio.run(main())

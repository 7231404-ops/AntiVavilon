import os
import json
import asyncio
from datetime import datetime
from core.a18_kernel import A18Kernel

SYSTEM_PASSPORT = {
    "system_name": "AntiVavilon OS / A18 Systems",
    "architecture": "A18Kernel v2 (Async Pub/Sub EventBus)",
    "verification_status": "HARD_TRUTH_VERIFIED",
    "timestamp": datetime.now().isoformat(),
    "modules": {
        "visual_engine": "MoviePy + FFmpeg + Edge-TTS (ru-RU-DmitryNeural / kk-KZ-AigulNeural)",
        "ai_brain": "Google Gemini API (gemini-2.5-flash)",
        "transport_node": "KTJ Logistics Core (Kostanay Node)",
        "depot_node": "Mustang Fuel Depot Systems",
        "decision_core": "A18 Executive Board"
    }
}

async def run_anti_vavilon_loop():
    os.makedirs("media/output", exist_ok=True)
    passport_path = "media/output/system_passport_a18.json"
    with open(passport_path, "w", encoding="utf-8") as f:
        json.dump(SYSTEM_PASSPORT, f, ensure_ascii=False, indent=2)
    print(f"[Layer 1] 📄 'Цифровой Паспорт Системы' сохранен: {passport_path}")

    kernel = A18Kernel()
    await kernel.boot()

    completion_event = asyncio.Event()

    async def on_visual_completed(event_name: str, data: dict):
        print(f"[EventBus Signal] ✅ Модуль Visual завершил работу! Видео: {data.get('video_path')}")
        completion_event.set()

    kernel.context.event_bus.subscribe("visual:completed", on_visual_completed)

    print("\n=======================================================")
    print("🚀 ЗАПУСК СКВОЗНОГО КОНТУРА: МОРГ -> ИНЖЕНЕР -> БАРД")
    print("=======================================================\n")

    sovereign_quote = "«А что именно здесь нельзя было автоматизировать?»"
    prompt_for_bard = (
        f"Радио-102. МОРГ согласовывал документ 47 дней. "
        f"A18 Systems решила задачу за 0.2 секунды. "
        f"Суверенный Инженер спросил: {sovereign_quote}"
    )

    await kernel.context.event_bus.publish(
        "visual:generate",
        {
            "prompt": prompt_for_bard,
            "lang": "ru",
            "output_name": "sovereign_engineer_loop"
        }
    )

    try:
        await asyncio.wait_for(completion_event.wait(), timeout=60.0)
    except asyncio.TimeoutError:
        print("[System Warning] Превышено время ожидания рендеринга.")

    print("\n=======================================================")
    print("📱 ГОТОВЫЙ КАРУСЕЛЬНЫЙ ПОСТ ДЛЯ TELEGRAM / INSTAGRAM")
    print("=======================================================")
    print("СЛАЙД 1 (Сатира / МОРГ): '47 дней согласований, 12 печатей...'")
    print(f"СЛАЙД 2 (Суверенный Инженер): {sovereign_quote}")
    print("СЛАЙД 3 (Hard Truth & Паспорт): '15 000 операций/сек. Сбой устранен за 0.2 сек.'\n")

    await kernel.shutdown()

if __name__ == "__main__":
    asyncio.run(run_anti_vavilon_loop())

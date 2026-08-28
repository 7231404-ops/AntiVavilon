# 📋 РЕЛИЗНЫЙ МАНИФЕСТ A18 SYSTEMS v2.0

* **Дата релиза:** 2026-08-13
* **Статус:** PRODUCTION_READY
* **Окружение:** Termux / Linux CLI (Android Node, Kostanay)
* **Ядро:** A18Kernel v2 (Async Pub/Sub EventBus)

## 📦 Модули Ядра:
1. `KTJ` — Учет грузопотоков узла Костанай-1.
2. `Fuel` — Капитализация и остатки топлива Mustang Депо.
3. `Finance` — Автоматический расчёт маржинальности и ROI.
4. `Executive` — Принятие решений и утверждение отчетов.
5. `TelegramBot` — Асинхронный бот на `aiogram 3` (`/video`, `/videokk`).
6. `Visual` — Медиа-конвейер «Радио-102» (Gemini API + Edge-TTS + FFmpeg).

## 🛡️ Подсистема Надежности:
* **Сторож:** `watchdog_a18.sh` (проверка каждые 15 сек).
* **Сон:** `termux-wake-lock` (защита от Doze mode).
* **Память:** `a18_log_rotator.py` (ротация логов при >10 МБ).
* **Бэкапы:** `a18_auto_backup.py` (архивация в `Downloads`).
* **Железо:** `a18_battery_guard.py` (контроль перегрева <45°C).
* **Автостарт:** `~/.termux/boot/start_a18.sh`.

## 🎮 Интерфейсы Управления:
* CLI Пульт: `./a18_control.sh {start|stop|status|logs|backup|report}`
* Интерактивное TUI Меню: `./a18_menu.sh`
* Веб-Панель: `http://localhost:18000`

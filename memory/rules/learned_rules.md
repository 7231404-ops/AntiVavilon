# AntiVavilon Learned System Rules

## 1. Credentials & Channels
- **TG_BOT_TOKEN** и **TELEGRAM_TOKEN** должны быть синхронизированы в `.env` (права 600).
- Источник правды для телеметрии и отчетов: `.control_channel.env` и `config/.telegram.env`.

## 2. Audio & Media Pipeline
- Запрещено использовать `-c:a libmp3lame` для вещания готовых треков. Всегда использовать `-c:a copy`, чтобы избегать D-state блокировок I/O и перегрузки CPU.
- Порт 8000 зарезервирован за `radio_streamer.py`, порт 8088 — за `tubeteika_web_radio.py`.

## 3. Services & Persistence
- Флаги остановки `down` в `/usr/var/service/*/down` должны отсутствовать для обеспечения 100% автоподъема (9/9).
- Регулярный сброс файловых буферов (`sync`) высвобождает до 400 MB RAM.

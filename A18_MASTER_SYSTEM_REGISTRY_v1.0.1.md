# A18.SYSTEMS MASTER SYSTEM REGISTRY v1.0

Дата фиксации:
2026-08-04

Проект:
A18.SYSTEMS / AntiVavilon

---

# 1. TELEGRAM CONTROL PLANE

## Canonical Entry Point

Файл:

telegram_core.py


Статус:

ACTIVE


Роль:

PRIMARY TELEGRAM SYSTEM BOT


Runtime:

runit service:
a18-system-bot


Запуск:

runit
 └── a18-system-bot
      └── telegram_core.py


Polling Authority:

ONLY ONE INSTANCE


Защита:

A18 SINGLE INSTANCE LOCK

runtime/a18-system-bot.lock


---

# 2. TELEGRAM SERVICES

## ACTIVE SERVICES

### telegram_core.py

Назначение:

- основной Telegram интерфейс A18
- команды управления
- статус системы
- взаимодействие с ядром A18


### a18_tele_dispatcher.py

Назначение:

- операционные отчёты
- уведомления
- диспетчерский контур


### dispatcher_control.py

Назначение:

- контрольные отчёты
- отправка состояния системы


### a18_ktj_telegram_alert_v1_3.py

Назначение:

- КТЖ / промышленный контур
- риск-уведомления


Статус:

MODULE


---

# 3. FROZEN COMPONENTS

Следующие файлы НЕ являются точкой входа:

- a18_sales_bot.py
- depo_bot.py
- app/a18_sales_bot.py
- bot.py
- main_bot.py


Причина:

- возможный конфликт polling
- исторические эксперименты
- отдельные Telegram-контуры


---

# 4. ARCHIVE

Замороженные версии:

- archive/**
- backups/**


Назначение:

только история изменений.


---

# 5. SECURITY RULES

Запрещено:

- запускать telegram_core.py вручную параллельно runit
- создавать второй polling с тем же BOT_TOKEN
- хранить токены внутри исходников


Разрешено:

- запуск только через runit
- токены только через .env
- отдельные токены для отдельных ботов


---

# 6. CURRENT STATE

Telegram Control Plane:

🟢 OPERATIONAL


Canonical Owner:

telegram_core.py


Duplicate Polling:

NOT DETECTED


Conflict 409:

RESOLVED


---

END OF REGISTRY

---

# 7. AUTONOMOUS SUBSYSTEMS (non-Telegram)

## Visual Pipeline (ACTIVE)
- a18_visual_worker_v6.py — обработчик очереди генерации изображений (Kandinsky)
- a18_visual_dispatcher.py — постановка задач в очередь
- a18_kandinsky_client_v4.py — клиент Kandinsky API (MOCK/REAL)
- a18_visual_asset_manager.py — сохранение и учёт сгенерированных ассетов
- a18_visual_queue.py — управление файловой очередью
- a18_visual_sender.py — доставка результатов
Runtime: cron (run_visual_worker.sh каждые 5 мин)

## Financial & Analytical Engines
Группа модулей a18_capital_*, a18_depot_value_*, a18_enterprise_*, a18_roi_* — расчёт и визуализация экономических показателей (выполняются по требованию).

## Content & Media
Модули генерации аудио, видео, презентаций (radio_handler, generate_clip, a18_presentation_builder и др.) — работают в semi-automatic режиме.

Все перечисленные подсистемы не используют Telegram polling и не конфликтуют с основным ботом.

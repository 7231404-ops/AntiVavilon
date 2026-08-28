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

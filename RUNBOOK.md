# RUNBOOK — AntiVavilon

Оперативная память. Что где лежит, что делать при проблемах.

## Где что лежит

Проект: `/data/data/com.termux/files/home/AntiVavilon`

### Базы данных
- `data/mustang_depot.db` — БД guard'ов
- `antivavilon.db` — evidence_reports + история смен
- `a18_docflow.db`, `omnipost.db` — вспомогательные

### Модули
- `modules/evidence_gate_engine.py:live_check` — 6 сервисов
- `modules/*_guard.py` — 9 guard'ов
- `scripts/learn.py` — память + недельный отчёт
- `offsite_backup.py` — бэкап в Telegram
- `scripts/run_shift_cycle.sh` — смены

### Конфиги и секреты
- `~/AntiVavilon/.env` — главный. TELEGRAM_BOT_TOKEN (@a18_transcribe_bot), R2
- `~/AntiVavilon/.control_channel.env` — второй бот (@A18_SYSTEMS_bot)
- `config/solutions_catalog.json` — каталог автофиксов

### Логи
- `logs/cron_shifts.log` — смены
- `logs/schema_alerts.log` — дрейф схемы
- `logs/offsite_backup.log` — бэкапы
- `logs/learn.log` — память системы
- `var/logs/watchdog.log` — sheriff + watchdog
- `logs/boot/A18_BOOT_*.log` — логи загрузки

### Отчёты
- `reports/memory/YYYY-MM-DD.json` — ежедневные снимки
- `reports/weekly_learning_report.txt` — недельная сводка
- `reports/shifts/shift_*.log` — полные отчёты смен

### Boot-директория
- `~/.termux/boot/00-a18-services` — bootstrap
- `~/.termux/boot/start_antivavilon_radio.sh` — радио
- `~/.termux/boot_backup/` — старые версии

## Живые боты

| Бот | Где токен | Кто использует |
|---|---|---|
| @a18_transcribe_bot | ~/AntiVavilon/.env | бэкапы, отчёты смен |
| @A18_SYSTEMS_bot | ~/AntiVavilon/.control_channel.env | watchdog, алерты |

Chat ID: 1853566764

## Что делать при FAIL

### "нет активных демонов" (DEGRADED)
Проверь target_svcs в modules/evidence_gate_engine.py:live_check.

grep -A10 "target_svcs" modules/evidence_gate_engine.py | head -15

### "таблицы отсутствуют в mustang_depot.db" (CRITICAL)
Запусти:

python3 modules/schema_guard.py
python3 modules/mustang_guard.py
sqlite3 data/mustang_depot.db ".tables"

### "Службы остановлены" (WARNING)
Проверь runit:

sv status /data/data/com.termux/files/usr/var/service/*

Если down:

sv up /data/data/com.termux/files/usr/var/service/имя

### "TELEGRAM_BOT_TOKEN не найден"
Токен в ~/AntiVavilon/.env. Проверь:

ls -la ~/AntiVavilon/.env
grep 'TELEGRAM_BOT_TOKEN' ~/AntiVavilon/.env | head -1

## Как проверить здоровье (5 минут)

### 1. Сервисы
sv status /data/data/com.termux/files/usr/var/service/* | grep -v '^run:'

Пустой вывод = все UP.

### 2. Cron
crontab -l

11 задач. Ожидай run_shift_cycle, offsite_backup, learn.py, report_node.sh.

### 3. Свежие события
python3 scripts/learn.py
cat reports/memory/$(date -u +%Y-%m-%d).json

Если CRITICAL: 0, WARNING: 0 — норма.

### 4. Прогон смены
bash scripts/run_shift_cycle.sh DAY
tail -30 logs/cron_shifts.log

### 5. Тренд за неделю
python3 scripts/learn.py --weekly
cat reports/weekly_learning_report.txt

## Что автоматически

| Время UTC | Задача |
|---|---|
| 03:17 | Бэкап БД + кода в Telegram |
| 08/12/18 | report_node.sh |
| 0 */4 | Integrity check БД |
| 09/14/21 | Смена + schema drift check |
| 22:00 | learn.py снимок дня |
| Пн 22:00 | Недельная сводка в Telegram |

При ребуте: Termux:Boot -> 00-a18-services -> 11 сервисов -> смена BOOT.

## Восстановление после катастрофы

1. Установить Termux + Termux:Boot из F-Droid.
2. Скачать из Telegram два архива (vault + code).
3. Распаковать в ~/AntiVavilon.
4. Установить пакеты:

pkg install python sqlite cronie termux-services termux-api
pip install requests

5. Запустить сервисы:

source $PREFIX/etc/profile.d/start-services.sh

6. Проверить:

bash scripts/run_shift_cycle.sh BOOT

## Полезные ссылки

- F-Droid Termux: https://f-droid.org/packages/com.termux/
- F-Droid Termux:Boot: https://f-droid.org/packages/com.termux.boot/
- APK Termux:Boot: https://f-droid.org/repo/com.termux.boot_1000.apk

## Что НЕ делать

- Не редактировать .bashrc для boot-логики. Boot-скрипты в ~/.termux/boot/.
- Не запускать демоны вручную — для этого runit (sv up).
- Не использовать ps | grep для проверки сервисов — только sv status.
- Не делать DROP TABLE без бэкапа. CREATE TABLE IF NOT EXISTS — тоже ловушка.

Обновлено: 2026-10-02

# 53 инцидента за неделю → 0

**TL;DR:** за 7 дней система выдала 165 отчётов, из них 53 — FAIL или DEGRADED. Все 53 — две корневые причины. Понадобилось 12 часов, 5 коммитов и одна миграция БД. Вчера — 5 инцидентов. Завтра будет 0.

---

## Что за система

У меня на Android-телефоне живёт AntiVavilon — автономный узел на Termux. Никаких облаков, никаких подписок. Внутри:

- 11 runit-сервисов: радио 432 Гц на порту 8888, дашборд, watchdog, Telegram-пульт;
- SQLite-базы: mustang_depot.db, antivavilon.db, ещё три;
- 12 guard-модулей: агро, энергетика, минералы, CBDC, схема, enforcement;
- cron: 11 задач, включая off-site бэкап в Telegram и смены 09/14/21;
- evidence_reports: 1179 записей о состоянии системы.

Всё это работало. Но логи cron каждую смену присылали одно и то же.

---

## Симптомы

Открыл cron_shifts.log — и увидел:

СТАТУС: FAIL
ФАКТ: Агро-таблицы отсутствуют в mustang_depot.db

СТАТУС: FAIL
ФАКТ: Таблицы энергетики отсутствуют в mustang_depot.db

СТАТУС: FAIL
ФАКТ: Таблицы минерального контура отсутствуют в mustang_depot.db

СТАТУС: DEGRADED
ФАКТ: Активные службы локального узла: нет активных демонов.

Каждую смену. Трижды в день. Месяцами.

Заглянул в evidence_reports — статистика:

- CYCLE PASS — 823 (69.8%)
- CYCLE DEGRADED — 138 (11.7%)
- UNKNOWN FAIL — 87 (7.4%)

---

## Ошибка №1: SCHEMA_MISSING не равно сломанная схема

Guard'ы говорили «схема повреждена». Я лез в PRAGMA table_info — и видел пустоту. Не «неправильные колонки», а вообще пустоту.

Проверил все базы:

for f in data/*.db; do
  sqlite3 "$f" "SELECT name FROM sqlite_master WHERE type='table'
                AND name IN ('agro_fields','power_tariff_optimization',
                             'critical_minerals_registry');"
done

Ни одной таблицы ни в одной базе. Они не были повреждены. Их никогда не создавали.

Урок №1: «повреждена» и «не существует» — разные диагнозы.

Создал миграцию — 6 таблиц. Agro и mineral guard'ы — PASS. Energy упал:

sqlite3.OperationalError: no such column: prevented_loss_kzt_m

Урок №2: CREATE TABLE IF NOT EXISTS — ловушка. Если таблица уже есть с другой схемой, команда молча её пропускает.

Проверил: таблица была, но с колонками chp_id, a18_maintenance_decision, status — и без prevented_loss_kzt_m, station_id, facility_name, region.

Решение: не пересоздавать, а добавить:

ALTER TABLE chp_heating_telemetry ADD COLUMN prevented_loss_kzt_m REAL NOT NULL DEFAULT 0;
ALTER TABLE chp_heating_telemetry ADD COLUMN station_id TEXT;

Итого: 6 таблиц + 8 колонок. Все три guard'а — PASS.

---

## Ошибка №2: фантомные демоны

DEGRADED по демонам. live_check внутри evidence_gate_engine.py искал:

target_svcs = ["a18-gateway", "a18-dispatcher",
               "a18-schema-guard", "gateway_hub.py", "postgres"]

Поиск — ps aux | grep имя.

Ни одного из этих процессов в системе нет. И никогда не было. Реально работают: radio_engine.py, tubeteika_web_radio.py, telegram_remote.py, mesh_watchdog_v4.py, utopia_mesh_server.py, a18_dashboard_mesh_server.py.

live_check их не искал. Возвращал DEGRADED «нет активных демонов». Каждую смену.

Урок №3: ps aux | grep — плохой способ проверки сервисов. Если у тебя runit — используй sv status. ps показывает процессы, sv — состояние сервисов. Разные вещи.

Переписал live_check на реальные 6 имён. PASS.

---

## Ошибка №3: автостарт в .bashrc

Нашёл в ~/.bashrc три блока автостарта:

- termux-wake-lock — три раза
- crond — дважды (при том что он уже runit-сервис)
- bash ~/AntiVavilon/watchdog.sh — который крутится в while true

.bashrc выполняется при каждом открытии Termux. Termux:Boot открывает Termux при загрузке. Каждое новое окно — новый watchdog.sh.

За 2 часа в watchdog.log было 5 записей «Автопилот запущен». 5 процессов while true в памяти.

Урок №4: .bashrc — не место для boot-логики. Boot-скрипты — в ~/.termux/boot/. Демоны — под runit. Расписание — в cron.

Закомментировал автостарт. Убил висящие процессы. watchdog.sh заменил двумя cron-задачами. sheriff_watchdog.sh оформил как runit-сервис с циклом 300 секунд.

---

## Результат

learn.py — скрипт, который раз в сутки делает снимок и раз в неделю пишет сводку. Первая неделя:

📚 WEEKLY LEARNING REPORT
2026-09-25 - 2026-10-02

Всего событий: 165
- PASS: 112
- DEGRADED: 14
- FAIL: 39

Инциденты по дням:
- 28.09: 12
- 29.09: 12
- 30.09: 12
- 01.10: 12
- 02.10: 5 (день фикса)

Категории проблем:
- 39x SCHEMA_MISSING
- 14x SERVICE_DOWN

53 инцидента. Две причины. Оба фикса — на 20 минут.

Это была не неделя мелких поломок. Это была одна большая ошибка (таблиц нет) и одна глупая (guard ищет не то). Обе — месяцами в проде.

---

## Что теперь автоматически

- 03:17 — бэкап БД + кода в Telegram (2 архива)
- 08/12/18 — отчёты report_node.sh
- 0 */4 — integrity check БД
- 09/14/21 — смена + schema drift check
- 22:00 — снимок дня в reports/memory/
- Пн 22:00 — недельная сводка в Telegram

При ребуте телефона: Termux:Boot -> 00-a18-services -> 11 сервисов -> смена BOOT.

---

## Что я понял

1. «Повреждена» и «не существует» — разные вещи. Читай текст ошибок в коде, а не в логах.

2. CREATE TABLE IF NOT EXISTS — не идемпотентная миграция. Нужны явные ALTER TABLE ADD COLUMN.

3. Runit есть — sv используй, а не ps. Разные вещи, разные результаты.

4. .bashrc — не boot-скрипт. Демоны — в runit. Расписание — в cron. Boot — в ~/.termux/boot/.

5. 53 инцидента = 2 причины. Агрегаты работают. Одна строка «покажи распределение по категориям» даёт больше, чем 100 записей в логе.

---

## Что дальше

Система стала памятью: раз в сутки снимок, раз в неделю сводка. Следующий шаг — каталог автофиксов: SERVICE_DOWN и TOKEN_NOT_FOUND закрываются без оператора. Не нейросеть. Справочник «что делать». 80% эффекта при 20% усилий.

Написано с телефона. Всё работает на Android, без облака, без подписок.

---

Если интересна техническая сторона — пиши в комментариях. Если интересна серия «автономный узел на Termux» — скажи, продолжу.

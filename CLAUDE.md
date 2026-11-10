# Узел «Цитадель А-18» (AntiVavilon)

## Архитектура и окружение
- Среда: Termux (Android), архитектура aarch64
- Стек: Python 3.13, SQLite 3, Shell/Bash, runit (`sv`)
- Основные компоненты:
  - `gumroad_ping.py`: HTTP-демон на порту 8085 для приема вебхуков
  - `gumroad_orders.db`: Реляционная база данных событий и транзакций
  - `monitor.sh`: Дежурный фоновый монитор процессов
  - Службы: супервизор runit (`$PREFIX/var/service/`)

## Базовые команды обслуживания
- Статус служб: `sv status gumroad_ping cloudflared`
- Перезапуск вебхук-демона: `sv restart gumroad_ping`
- Проверка базы данных: `sqlite3 ~/AntiVavilon/gumroad_orders.db "PRAGMA integrity_check;"`
- Сводка событий: `sqlite3 ~/AntiVavilon/gumroad_orders.db "SELECT count(*), sum(price)/100.0 FROM events;"`
- Проверка порта локально: `curl -I http://127.0.0.1:8085/`

## Правила безопасности и разработки
- Никогда не коммитить и не логировать TELEGRAM_TOKEN и API-ключи открытым текстом.
- Любые секреты подтягивать строго из `.env` или переменных окружения.
- Не производить деструктивные операции над `gumroad_orders.db` без предварительного `.backup`.
- Учитывать лимит дискового пространства Termux (не генерировать неконтролируемые дампы).

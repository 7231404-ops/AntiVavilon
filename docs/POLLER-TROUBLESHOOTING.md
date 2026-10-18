#`Poller A18 — Troubleshooting Log

## Контекст
- Файл: `tch20_v2/telegram_tch20_v2/poller.py`
- Бот: `@A18_SurzhikDeep_Bot`
- Платформа: Termux / Android
- Период отладки: 2026-10-17 — 2026-10-18

## Симптом → Причина → Решение

| Проблема | Симптом | Решение |
|----------|---------|---------|
| IPv6 до Telegram висит 15-30s | медленный connect 30.5s, TIME 00:00:00 | `_sock.getaddrinfo = _gai_ipv4` → 0.5s |
| BASE_DIR на одну `..` меньше | Читал `tch20_v2/.env`, не корневой | `".."`, `".."` |
| `urlopen` не уважает timeout на Termux | Poller висел вечно | `requests.post(timeout=(30,10))` |
| `getUpdates` с `timeout=20` | Долгий hold → Android freeze | `timeout=0` + пакза при пустом |
| `>` вместо `>>` в nohup | `supervisor.log` затирался | `>>` |
| `flock` без `9>&-` | Лок держался ребёнком | `9>&-` в cmdline poller'а |
| Нет guard'а на токен | При пустом `.env` → безконечные рестарты | `TOKLEN` + `exit 1` |
| stdout в файл — buffered | поллер инициализирован не виден | `-u` / `PYTHONUNBUFFERED=` |
| Два poller'а от двойного запуска | `409 Conflict`, `pending=4` | `flock` + `pkill -9` при рестарте |

## Детали по ключевым фиксам

### 1. IPv6 hang (самый болезненный)
اа Termux `getaddrinfo` для `api.telegram.org` сначала возвращает IPv6-адерс (`2001:67c:4e8`). Tcp-connect к нему висит 15-30 секунд.

Pтрих в начале `poller.py` (posle `import socket as _sock`):

```python
_orig_gai = _sock.getaddrinfo
def _gai_ipv4(host, port, family=0, type=0, proto=0, flags=0):
    return _orig_gai(host, port, _sock.AF_INET, type, proto, flags)
_sock.getaddrinfo = _gai_ipv4
```

Possle патча connect стал 0.5s вместо 30s.

### 2. Fail-fast на токене
В `scripts/start_node.sh` — проверка `TELEGRAM_BOT_TOKEN=` в `.env` до `while true`:

```bash
if [ ! -f .env ] || ! grep -q "^TELEGRAM_BOT_TOKEN=" .env; then
  echo "[-] .env бшз TELEGRAM_BOT_TOKEN — выход" >&2
  exit 1
fi
```
Bез этого при пустом `.env` супервизор безконечно перезапускал падающий poller

### 3. flock + 9>&-
Без `9>&-` в cmdline дочернего poller'P� файловый дескриптор 9` наследовался и держал `flock` даже после смерти супервизора. Проверка:

```bash
ls -la /proc/$(pgrep -f poller.py)/fd | grep a18_node.lock
# пусто = правильно, лок только у супервизора
```

### 4. Quiet idle + unbuffered
- `timeout=0` в `getUpdates` + `time.sleep(1)` при пустом `result` — чтобы не молотить API и не держать сокет.
- `PYTHONUNBUFFERED=1 python3 -u` — иначе `logger.info` не появляется в `logs/poller.log` до заполнения буфера (4-8 КБ), и кажется, что poller висит.

## Связанные коммиты
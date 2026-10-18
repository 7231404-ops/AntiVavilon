# Poller A18 — Troubleshooting Log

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
| `getUpdates` с `timeout=20` | Долгий hold → Android freeze | `timeout=0` + пауза при пустом |
| `>` вместо `>>` в nohup | `supervisor.log` затирался | `>>` |
| `flock` без `9>&-` | Лок держался ребёнком | `9>&-` в cmdline poller'а |
| Нет guard'а на токен | При пустом `.env` → бесконечные рестарты | `TOKLEN` + `exit 1` |
| stdout в файл — buffered | поллер инициализирован не виден | `-u` / `PYTHONUNBUFFERED` |
| Два poller'а от двойного запуска | `409 Conflict`, `pending=4` | `flock` + `pkill -9` при рестарте |

## Детали по ключевым фиксам

### 1. IPv6 hang (самый болезненный)
На Termux `getaddrinfo` для `api.telegram.org` сначала возвращает IPv6-адрес (`2001:67c:4e8:f004::9`), и TCP-connect к нему висит 15–30 секунд. `curl -6` vs `curl -4` наглядно это показывает.
Патч в начале `poller.py` (после `import socket as _sock`):

    _orig_gai = _sock.getaddrinfo
    def _gai_ipv4(host, port, family=0, type=0, proto=0, flags=0):
        return _orig_gai(host, port, _sock.AF_INET, type, proto, flags)
    _sock.getaddrinfo = _gai_ipv4

После патча connect стал 0.5s вместо 30s.

### 2. Fail-fast на токене
В `scripts/start_node.sh` — проверка `TELEGRAM_BOT_TOKEN=` в `.env` **до** `while true`:

    if [ ! -f .env ] || ! grep -q "^TELEGRAM_BOT_TOKEN=" .env; then
      echo "[-] .env без TELEGRAM_BOT_TOKEN — выход." >&2
      exit 1
    fi

Без этого при пустом `.env` супервизор бесконечно перезапускал падающий poller.
### 3. flock + 9>&-
Без `9>&-` в cmdline дочернего poller'а файловый дескриптор `9` наследовался и держал `flock` даже после смерти супервизора. Проверка:

    ls -la /proc/$(pgrep -f poller.py)/fd | grep a18_node.lock
    # пусто = правильно, лок только у супервизора

### 4. Quiet idle + unbuffered
- `timeout=0` в `getUpdates` + `time.sleep(1)` при пустом `result` — чтобы не молотить API и не держать сокет.
- `PYTHONUNBUFFERED=1 python3 -u` — иначе `logger.info` не появляется в `logs/poller.log` до заполнения буфера (4–8 КБ), и кажется, что poller висит.

## Связанные коммиты

- `a0b5068` — fix(poller): IPv4-only getaddrinfo, requests timeout, quiet idle loop, unbuffered logs
- `12f64b4` — fix(node): release flock fd in child poller
- `6446496` — feat(node): fail-fast guard for TELEGRAM_BOT_TOKEN

## Как проверить, что фиксы живы

    grep -n "_gai_ipv4" tch20_v2/telegram_tch20_v2/poller.py
    grep -n "TOKLEN" scripts/start_node.sh
    pgrep -af "poller.py|start_node.sh"
    tail -n 5 logs/poller.log | grep "Входящий текст"
На Termux `getaddrinfo` для `api.telegram.org` сначала возвращает IPv6-адрес (`2001:67c:4e8:f004::9`), и TCP-connect к нему висит 15–30 секунд. `curl -6` vs `curl -4` наглядно это показывает.

Патч в начале `poller.py` (после `import socket as _sock`):

```python
_orig_gai = _sock.getaddrinfo
def _gai_ipv4(host, port, family=0, type=0, proto=0, flags=0):
    return _orig_gai(host, port, _sock.AF_INET, type, proto, flags)
_sock.getaddrinfo = _gai_ipv4

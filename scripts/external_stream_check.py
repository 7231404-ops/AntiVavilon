#!/usr/bin/env python3
"""Внешняя проверка эфира со state machine: OK → WARN → DOWN → RECOVERED."""
import sys, time, json
import urllib.request, urllib.error
from pathlib import Path
from datetime import datetime

BASE = Path.home() / "AntiVavilon"
sys.path.insert(0, str(BASE / "scripts"))
from tg_queue import push_message, flush_queue

PUBLIC_URL = "https://radio.a18.systems/info"
LOCAL_INFO_URL = "http://127.0.0.1:8000/info"
STREAM_URL = "https://radio.a18.systems/stream"
LOG_FILE = BASE / "logs" / "external_check.log"
STATE_FILE = BASE / "data" / "external_check_state.json"
TIMEOUT = 20

FAIL_THRESHOLD = 3  # ошибок подряд до DOWN


def log(msg):
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    line = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}"
    print(line)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line + "\n")


def load_state():
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text())
        except Exception:
            pass
    return {
        "state": "OK",
        "consecutive_failures": 0,
        "first_failure_at": None,
        "alerted_down": False,
        "last_check": None,
        "last_block": None,
    }


def save_state(s):
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(s, ensure_ascii=False, indent=2), encoding="utf-8")


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Radio-102-Monitor/1.0"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return r.status, json.loads(r.read().decode("utf-8"))


def head_stream(url):
    req = urllib.request.Request(url, method="HEAD",
                                  headers={"User-Agent": "Radio-102-Monitor/1.0"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return r.status, r.headers.get("Content-Type", ""), r.headers.get("Content-Length", "")


def run_checks():
    """Возвращает (errors, details)."""
    errors = []
    details = {}

    # 1. /info (внешний healthcheck + локальные метаданные эфира)
    try:
        status, data = fetch_json(PUBLIC_URL)
        if status != 200:
            errors.append(f"/info HTTP {status}")
        else:
            # Забираем детальный current_block из локального вещателя
            try:
                l_status, l_data = fetch_json(LOCAL_INFO_URL)
                if l_status == 200 and l_data.get("current_block"):
                    details["block"] = l_data.get("current_block")
                    details["offset"] = l_data.get("offset_sec")
                    details["duration"] = l_data.get("duration_sec")
                else:
                    details["block"] = data.get("current_block") or "Эфир онлайн"
            except Exception:
                details["block"] = data.get("current_block") or "Эфир онлайн"
    except Exception as e:
        errors.append(f"/info недоступен: {e}")

    # 2. /stream
    try:
        status, ctype, clen = head_stream(STREAM_URL)
        if status != 200:
            errors.append(f"/stream HTTP {status}")
        elif "audio" not in ctype.lower():
            errors.append(f"/stream content-type={ctype}")
        else:
            details["stream_type"] = ctype
            details["stream_size"] = clen
    except Exception as e:
        errors.append(f"/stream недоступен: {e}")

    return errors, details


def main():
    state = load_state()
    now = datetime.now()
    now_iso = now.isoformat()

    log("=== Проверка ===")
    errors, details = run_checks()

    # === Успех ===
    if not errors:
        was_state = state["state"]
        log(f"[✓] OK: block='{details.get('block')}', "
            f"offset={details.get('offset')}/{details.get('duration')}")

        # Восстановление после DOWN
        if was_state == "DOWN":
            downtime_sec = 0
            if state.get("first_failure_at"):
                try:
                    first = datetime.fromisoformat(state["first_failure_at"])
                    downtime_sec = int((now - first).total_seconds())
                except Exception:
                    pass
            m, s = divmod(downtime_sec, 60)
            text = (
                f"🟢 <b>RADIO RECOVERED</b>\n"
                f"Сервис восстановлен\n"
                f"Простой: <b>{m} мин {s:02d} сек</b>\n"
                f"Текущий блок: {details.get('block', '—')}"
            )
            push_message(text)
            flush_queue()
            log(f"[+] RECOVERED (downtime {downtime_sec}s)")

        # Сбросить состояние
        state["state"] = "OK"
        state["consecutive_failures"] = 0
        state["first_failure_at"] = None
        state["alerted_down"] = False
        state["last_check"] = now_iso
        state["last_block"] = details.get("block")
        save_state(state)
        return 0

    # === Ошибка ===
    state["consecutive_failures"] += 1
    if state["first_failure_at"] is None:
        state["first_failure_at"] = now_iso
    fails = state["consecutive_failures"]
    log(f"[!] Ошибки ({fails}/{FAIL_THRESHOLD}): {errors}")

    # WARN (1..FAIL_THRESHOLD-1)
    if fails < FAIL_THRESHOLD:
        if state["state"] in ("OK", "RECOVERED"):
            text = (
                f"🟡 <b>RADIO WARN</b> {fails}/{FAIL_THRESHOLD} checks failed\n"
                + "\n".join(f"• {e}" for e in errors)
            )
            push_message(text)
            flush_queue()
        state["state"] = "WARN"
        state["last_check"] = now_iso
        save_state(state)
        return 1

    # DOWN (FAIL_THRESHOLD+)
    if not state["alerted_down"]:
        text = (
            f"🔴 <b>RADIO DOWN</b>\n"
            f"{fails} проверок подряд провалено\n\n"
            + "\n".join(f"• {e}" for e in errors)
            + f"\n\n<i>{now.strftime('%H:%M:%S')}</i>"
        )
        push_message(text)
        flush_queue()
        state["alerted_down"] = True
        log("[!] ALERT: DOWN")
    state["state"] = "DOWN"
    state["last_check"] = now_iso
    save_state(state)
    return 2


if __name__ == "__main__":
    sys.exit(main())

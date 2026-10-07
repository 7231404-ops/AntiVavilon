#!/usr/bin/env python3
import os
import sys
import re
import json
from datetime import datetime, timezone, timedelta
import a18_heuristic_engine as engine

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INCOMING_DIR = os.path.join(BASE_DIR, "incoming")
PROCESSED_DIR = os.path.join(BASE_DIR, "processed")
REPORT_PATH = os.path.join(BASE_DIR, "evidence_report.json")

# Нормативы депо ТЧ-20 Костанай
WARMUP_LIMIT_MINUTES = 90.0  # Максимальный регламентный прогрев
DEDUP_WINDOW_HOURS = 6       # Окно дедупликации: не создавать повторный EV, если такой же был за N часов


def _extract_loco_id(file_path):
    """
    Извлекает номер локомотива из имени файла.
    Поддерживает кириллицу и латиницу, верхний и нижний регистр.
    Примеры:
        kpd_tem2_108_oct06.txt     -> ТЭМ2-108
        kpd_ТЭМ2_412_shift.txt     -> ТЭМ2-412
        kpd_2te10m_108.txt         -> 2ТЭ10М-108
        kpd_2ТЭ10У_55.txt          -> 2ТЭ10М-55
    """
    name = os.path.basename(file_path)

    # ТЭМ / TEM с номером серии: ТЭМ2-108, ТЭМ-108, TEM2-108, tem_108
    m = re.search(r"(Т[ЭЕ]М|[Tt][Ee][Mm])[-\s]?(\d+)[-_](\d+)", name, re.IGNORECASE)
    if m:
        return f"ТЭМ{m.group(2)}-{m.group(3)}"

    # 2ТЭ10М / 2TE10M / 2ТЭ10У — единым regex, номер захватывается сразу после серии
    m = re.search(r"2[-\s]?[ТT][ЭE]10[МMУUмmuу]?[-\s_]?(\d+)", name, re.IGNORECASE)
    if m:
        return f"2ТЭ10М-{m.group(1)}"

    return "ТЭМ2-НЕИЗВ"


def _is_duplicate(loco_id, duration_minutes, section):
    """
    Проверяет, было ли такое же WARMUP_TELEMETRY событие за последние DEDUP_WINDOW_HOURS часов.
    Возвращает (is_dup, existing_id).
    """
    try:
        with open(REPORT_PATH, "r", encoding="utf-8") as rf:
            report = json.load(rf)
    except (FileNotFoundError, json.JSONDecodeError):
        return False, None

    cutoff = datetime.now(timezone.utc) - timedelta(hours=DEDUP_WINDOW_HOURS)

    for fact in report.get("facts", []):
        if fact.get("type") != "WARMUP_TELEMETRY":
            continue
        det = fact.get("details", {})
        if (det.get("locomotive_id") == loco_id
                and abs(det.get("duration_minutes", 0) - duration_minutes) < 0.1
                and det.get("section") == section):
            ts_raw = fact.get("timestamp", "")
            try:
                ts = datetime.fromisoformat(ts_raw.replace("Z", "+00:00"))
            except (ValueError, AttributeError):
                continue
            if ts >= cutoff:
                return True, fact.get("id", "?")

    return False, None


def parse_kpd_log(file_path):
    print(f"[*] Анализ сырого лога КПД-3П: {os.path.basename(file_path)}")

    loco_id = _extract_loco_id(file_path)
    total_idle_minutes = 0.0

    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
        lines = f.readlines()

    timestamps = []
    for line in lines:
        line = line.strip()
        if not line or line.startswith("#"):
            continue

        time_match = re.search(r"\b(\d{1,2}:\d{2}(?::\d{2})?)\b", line)
        if time_match:
            parts = re.split(r"[,;\t]+", line)
            speed = 0.0
            for p in parts:
                try:
                    val = float(p.strip())
                    if 0.0 <= val <= 120.0:
                        speed = val
                        break
                except ValueError:
                    continue

            if speed == 0.0:
                timestamps.append(time_match.group(1))

    # Расчёт продолжительности непрерывной стоянки
    if len(timestamps) >= 2:
        try:
            fmt = "%H:%M:%S" if len(timestamps[0].split(":")) == 3 else "%H:%M"
            t_start = datetime.strptime(timestamps[0], fmt)
            t_end = datetime.strptime(timestamps[-1], fmt)
            delta_min = (t_end - t_start).total_seconds() / 60.0
            if delta_min > 0:
                total_idle_minutes = delta_min
        except Exception:
            total_idle_minutes = len(timestamps) * 0.5

    print(f"[*] Локомотив: {loco_id}")
    print(f"[*] Выявлена стоянка с работой дизеля: {total_idle_minutes:.1f} мин. (Норма: {WARMUP_LIMIT_MINUTES} мин.)")

    if total_idle_minutes > WARMUP_LIMIT_MINUTES:
        section = "Выгрузка КПД-3П / Депо ст. Костанай"

        # --- Дедупликация ---
        is_dup, existing_id = _is_duplicate(loco_id, total_idle_minutes, section)
        if is_dup:
            print(f"[~] Дубль события (уже зафиксировано как {existing_id}). Пропускаю.")
            return False

        excess = total_idle_minutes - WARMUP_LIMIT_MINUTES
        print(f"[!] Превышение норматива на {excess:.1f} мин. Фиксация инцидента...")
        engine.analyze_raw_event("WARMUP_TELEMETRY", {
            "locomotive_id": loco_id,
            "duration_minutes": total_idle_minutes,
            "section": section
        })
        return True
    else:
        print("[+] Нарушений регламента прогрева не обнаружено.")
        return False


if __name__ == "__main__":
    if len(sys.argv) > 1:
        parse_kpd_log(sys.argv[1])
    else:
        os.makedirs(INCOMING_DIR, exist_ok=True)
        os.makedirs(PROCESSED_DIR, exist_ok=True)
        for fname in os.listdir(INCOMING_DIR):
            if fname.lower().endswith((".txt", ".dat", ".log")):
                fpath = os.path.join(INCOMING_DIR, fname)
                parse_kpd_log(fpath)
                os.rename(fpath, os.path.join(PROCESSED_DIR, fname))

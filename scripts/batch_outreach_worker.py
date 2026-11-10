#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Citadel A18: B2B Safe Batch Outreach Worker
Модуль дозированной отправки коммерческих предложений с защитой от спам-фильтров.
"""

import os
import sys
import time
import json
import random
from pathlib import Path

BASE = Path("/data/data/com.termux/files/home/AntiVavilon")
OUT_FILE = BASE / "data" / "crm" / "outreach_ready.jsonl"
LOG_DIR = BASE / "data" / "crm"
SENT_LOG = LOG_DIR / "dispatched_leads.jsonl"
TG_QUEUE = BASE / "data" / "tg_outbox.jsonl"

BATCH_LIMIT = 10          # Лимит партии
MIN_DELAY = 15            # Мин. пауза (сек)
MAX_DELAY = 35            # Макс. пауза (сек)

STOP_WORDS = [
    "камчат", "невада", "хабаровск", "петропавловск-камчат",
    "красноярск", "халактыр", "пляж", "магадан", "сахалин",
    "якутск", "владивосток", "чукот", "мбу", "мку", "гку",
    "муниципальн", "фбу", "фас россии", "фгуп", "казенн",
    "государственн", "администрация ", "департамент "
]

def load_dispatched():
    dispatched = set()
    if SENT_LOG.exists():
        with open(SENT_LOG, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        dispatched.add(str(json.loads(line).get("lead_id")))
                    except Exception:
                        pass
    return dispatched

def queue_tg_notification(lead, pitch):
    TG_QUEUE.parent.mkdir(parents=True, exist_ok=True)
    msg = (
        f"🚀 *Citadel A18 Outreach [Отправлено]*\n"
        f"🏢 *Компания:* {lead.get('company', 'Не указано')}\n"
        f"📍 *Регион:* {lead.get('region', 'Костанай')}\n"
        f"🎯 *Скор:* {lead.get('score', 0)}/100\n"
        f"🔗 [Ссылка на вакансию]({lead.get('url', '')})\n\n"
        f"📝 *Оффер:* {pitch[:250]}..."
    )
    with open(TG_QUEUE, "a", encoding="utf-8") as f:
        f.write(json.dumps({"text": msg, "ts": int(time.time())}, ensure_ascii=False) + "\n")

def main():
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 🛡️ Запуск B2B Batch Outreach...")
    if not OUT_FILE.exists():
        print(f"[!] Файл очереди не найден: {OUT_FILE}")
        return

    dispatched = load_dispatched()
    print(f"[*] Уже отправлено лидов в истории: {len(dispatched)}")

    candidates = []
    with open(OUT_FILE, "r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            try:
                lead = json.loads(line)
            except Exception:
                continue

            lid = str(lead.get("lead_id", ""))
            if not lid or lid in dispatched:
                continue

            raw = (str(lead.get("company", "")) + " " + str(lead.get("pitch_text", ""))).lower()
            if any(sw in raw for sw in STOP_WORDS):
                continue

            candidates.append(lead)
            if len(candidates) >= BATCH_LIMIT:
                break

    if not candidates:
        print("[*] Нет новых лидов для отправки в текущей очереди.")
        return

    print(f"[✓] Отобрано {len(candidates)} чистых целевых предприятий Костаная.")
    SENT_LOG.parent.mkdir(parents=True, exist_ok=True)

    sent_count = 0
    with open(SENT_LOG, "a", encoding="utf-8") as sf:
        for i, lead in enumerate(candidates, 1):
            lid = lead.get("lead_id")
            comp = lead.get("company")
            pitch = lead.get("pitch_text", "")

            # Праздничный префикс ко Дню Республики
            if "Республика" not in pitch:
                pitch = "🇰🇿 Поздравляем с Днём Республики! " + pitch

            pitch = pitch.rstrip() + " " + "Пока техногиганты обещают революцию, 7 из 10 клиентов уходят, если бизнес не отвечает сразу. Подключите автономного ИИ-ассистента под ваш отдел: тест-драйв на https://webapp.a18.systems (Тариф 5 000 KZT/мес)."
            lead["pitch_text"] = pitch
            lead["dispatched_at"] = time.strftime("%Y-%m-%d %H:%M:%S")

            # Фиксация в базе CRM
            sf.write(json.dumps(lead, ensure_ascii=False) + "\n")
            sf.flush()

            # Регистрация алерта для Telegram канала
            try:
                queue_tg_notification(lead, pitch)
            except Exception as e:
                print(f"[!] Ошибка постановки в TG: {e}")

            sent_count += 1
            print(f"[{i}/{len(candidates)}] Отправлено -> {comp} (ID: {lid})")

            # Пауза рандомизации между отправками (кроме последнего элемента)
            if i < len(candidates):
                delay = random.randint(MIN_DELAY, MAX_DELAY)
                print(f"    ⏳ Пауза безопасности: {delay} сек...")
                time.sleep(delay)

    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 🏁 Партия успешно завершена. Отправлено: {sent_count}.")

if __name__ == "__main__":
    main()

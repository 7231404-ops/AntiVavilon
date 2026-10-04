#!/usr/bin/env python3
import os
import json
import sqlite3
import hashlib
from datetime import datetime
from pathlib import Path
import urllib.request
import urllib.parse

BASE = Path.home() / "AntiVavilon"
DB_PATH = BASE / "data" / "kontur_leads.db"
EVIDENCE_DIR = BASE / "evidence" / "kontur"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)
EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)

ADMIN_CHAT_ID = "1853566764"
with open(BASE / "data" / "bot_token.txt") as f:
    BOT_TOKEN = f.read().strip()

def init_db():
    con = sqlite3.connect(DB_PATH)
    con.execute("""CREATE TABLE IF NOT EXISTS leads(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ts TEXT,
        name TEXT,
        phone TEXT,
        total INTEGER,
        status TEXT,
        scores TEXT,
        answers TEXT,
        evidence_hash TEXT,
        raw_json TEXT
    )""")
    con.commit()
    con.close()

init_db()

QUESTIONS = [
    {
        "q": "1/8. Клиент пишет в субботу в 22:30 в мессенджер с вопросом по цене. Что происходит?",
        "options": [
            ("A. Бот мгновенно отвечает, фиксирует номер и заносит в базу", 0),
            ("B. Уведомление вижу, отвечу в понедельник (если вспомню)", 2),
            ("C. Переписка тонет среди чатов, клиент уходит к другим", 3)
        ]
    },
    {
        "q": "2/8. Нужно поднять историю заказов клиента за 4 месяца. Где вы её ищете?",
        "options": [
            ("A. В локальной базе узла за 5 секунд по номеру телефона", 0),
            ("B. Листаю бесконечный чат WhatsApp или ищу в блокноте", 2),
            ("C. Нигде. Если клиент сам не сохранил чек — история стёрта", 3)
        ]
    },
    {
        "q": "3/8. Как происходит сдача работы или отгрузка товара после оплаты?",
        "options": [
            ("A. Поступление сверяется с выпиской, статус = Оплачено, формируется акт", 0),
            ("B. Смотрим скриншот из банковского приложения (без сверки счета)", 2),
            ("C. Всё на доверии: «потом скину», долг пишется на бумажке или в голове", 3)
        ]
    },
    {
        "q": "4/8. Сколько времени уходит на расчёт сметы и выставление счёта?",
        "options": [
            ("A. 1–3 минуты по шаблону прямо в мессенджере", 0),
            ("B. От 30 минут до полудня — вручную, звонки мастеру, Excel", 2),
            ("C. Полдня или день. Клиенты успевают «остыть»", 3)
        ]
    },
    {
        "q": "5/8. Как вы в 21:00 понимаете финансовые итоги дня?",
        "options": [
            ("A. В Telegram приходит сводка: касса, оплаты, долги, заказы", 0),
            ("B. Звоню администратору и 20 минут выясняю, сколько сдали", 2),
            ("C. Узнаю только в конце месяца, когда свожу концы с концами", 3)
        ]
    },
    {
        "q": "6/8. Если отключат внешний интернет или заблокируют облачную CRM?",
        "options": [
            ("A. Узел автономен: данные лежат локально у меня, работа продолжается", 0),
            ("B. Пауза, но часть записей спасут бумажные блокноты", 2),
            ("C. Полный паралич: клиентская база и контакты потеряны", 3)
        ]
    },
    {
        "q": "7/8. Сколько вы платите сторонним сервисам и CRM в год?",
        "options": [
            ("A. 0 ₸ — у меня суверенный узел без чужих подписок", 0),
            ("B. От 50 000 до 150 000 ₸ в год на разрозненные сервисы", 2),
            ("C. 0 ₸, но из-за ручного хаоса теряю в разы больше", 2)
        ]
    },
    {
        "q": "8/8. Можете ли вы уехать на 5 дней без связи?",
        "options": [
            ("A. Да, контур фиксирует заявки и шлёт 3 сводки в день", 0),
            ("B. Нет, телефон раскалится от звонков «Куда? Пришла ли оплата?»", 3),
            ("C. Исключено: без меня всё рухнет за двое суток", 3)
        ]
    }
]

def save_lead(name, phone, scores, answers_text):
    total = sum(scores)
    if total <= 4:
        status_key = "monolith"
        status_ru = "МОНОЛИТ (утечки минимальны, риск в защите)"
        loss_pct = "до 5%"
        offer = "Пакет «ТЕХНАДЗОР» (30 000 ₸/мес)"
    elif total <= 12:
        status_key = "leaky"
        status_ru = "ДЫРЯВЫЙ КАРМАН (потери на стыке заявок и оплат)"
        loss_pct = "15–25%"
        offer = "Пакет «БАЗОВЫЙ» (150 000 ₸)"
    else:
        status_key = "chaos"
        status_ru = "ХАОС И РУЧНОЙ РЕЖИМ (риск кассового разрыва)"
        loss_pct = "до 40%"
        offer = "Пакет «ХОЗЯИН-КОНТРОЛЬ» (250 000 ₸)"
        
    lost_leads_week = int(total / 2 + 2)

    payload = {
        "timestamp": datetime.now().isoformat(),
        "name": name,
        "phone": phone,
        "total": total,
        "status": status_key,
        "loss_pct": loss_pct,
        "lost_leads_week": lost_leads_week,
        "scores": scores,
        "answers": answers_text
    }
    raw_json = json.dumps(payload, ensure_ascii=False)
    ev_hash = hashlib.sha256(raw_json.encode('utf-8')).hexdigest()[:16]

    # Фиксация в БД
    con = sqlite3.connect(DB_PATH)
    con.execute("""INSERT INTO leads 
        (ts, name, phone, total, status, scores, answers, evidence_hash, raw_json)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (payload["timestamp"], name, phone, total, status_key, 
         json.dumps(scores), json.dumps(answers_text, ensure_ascii=False), ev_hash, raw_json))
    con.commit()
    con.close()

    # Фиксация Evidence-файла
    ev_file = EVIDENCE_DIR / f"{ev_hash}.json"
    ev_file.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    # Уведомление хозяина в Telegram
    msg = (
        f"🚨 <b>НОВЫЙ ЛИД: АУДИТ КОНТУРА</b>\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"• <b>Имя:</b> {name}\n"
        f"• <b>Телефон:</b> {phone}\n"
        f"• <b>Индекс уязвимости:</b> {total} из 23\n"
        f"• <b>Диагноз:</b> {status_ru}\n"
        f"• <b>Утечка выручки:</b> {loss_pct}\n"
        f"• <b>Теряется заявок:</b> ~{lost_leads_week} в неделю\n"
        f"• <b>Рекомендуемый оффер:</b> {offer}\n"
        f"• <b>Evidence Hash:</b> <code>{ev_hash}</code>\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"<i>Готовность к 10-минутному демо подтверждена.</i>"
    )
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = urllib.parse.urlencode({"chat_id": ADMIN_CHAT_ID, "text": msg, "parse_mode": "HTML"}).encode()
    urllib.request.urlopen(urllib.request.Request(url, data=data))
    return ev_hash, total, status_ru, loss_pct, lost_leads_week

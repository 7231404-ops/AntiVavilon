#!/usr/bin/env python3
import json
import re
import sqlite3
import subprocess
import time
from pathlib import Path
import sys
sys.path.insert(0, str(Path.home() / "AntiVavilon" / "scripts"))
sys.path.insert(0, str(Path.home() / "AntiVavilon"))
from verify_then_regenerate import log_fact_to_evidence
from lead_logger import log_lead
from render_certificate import make_qr_base64, detect_lan_ip


BASE_DIR = Path.home() / "AntiVavilon"
DB_PATH = BASE_DIR / "antivavilon.db"
CERT_DIR = BASE_DIR / "data/certificates"
SEEN_FILE = BASE_DIR / "logs/seen_notifications.json"

SEEN_FILE.parent.mkdir(parents=True, exist_ok=True)
CERT_DIR.mkdir(parents=True, exist_ok=True)

def get_seen_ids():
    if SEEN_FILE.exists():
        try:
            return set(json.loads(SEEN_FILE.read_text()))
        except Exception:
            return set()
    return set()

def save_seen_ids(seen_ids):
    SEEN_FILE.write_text(json.dumps(list(seen_ids)[-100:]))

def parse_kaspi_push(text):
    from decimal import Decimal, InvalidOperation
    lines = text.splitlines()
    target = None
    for ln in lines:
        low = ln.lower()
        if any(k in low for k in ["перевод", "пополн", "зачисл", "поступл", "оплат", "возврат"]):
            target = ln
            break
    if target is None:
        target = lines[0] if lines else text

    is_refund = any(k in target.lower() for k in ["возврат", "списание", "отмена", "refund"])

    # Ищем число: может начинаться с минуса, содержать пробелы, NBSP (\u00A0), NNBSP (\u202F)
    # Валюта может присутствовать (₸, KZT, тенге, тг) или отсутствовать в строке операции
    amount_match = re.search(r'(-?)\s*([0-9]+(?:[\s  ][0-9]{3})*(?:[.,]\d{1,2})?)\s*(?:₸|KZT|тенге|тг)?', target, re.IGNORECASE)
    if not amount_match:
        return None

    sign, num_str = amount_match.group(1), amount_match.group(2)
    clean = re.sub('[' + chr(32) + chr(0x00A0) + chr(0x202F) + ']', '', num_str).replace(',', '.')
    try:
        amount = int(Decimal(clean).quantize(Decimal('1')))
    except (InvalidOperation, ValueError):
        return None

    if is_refund or sign == '-':
        amount = -abs(amount)

    # Поиск печати A18 в тексте/комментарии: A18-XXXX
    seal_match = re.search(r'A18-([A-Za-z0-9]{4,16})', text)
    seal_hint = seal_match.group(1) if seal_match else None

    return {"amount": amount, "seal_hint": seal_hint, "raw": text, "is_refund": is_refund}

def seal_and_certify(order_id, client, seal, price):
    print(f"[*] АВТОПИЛОТ: Запечатывание ордера #{order_id} ({client}) на сумму {price} KZT...", flush=True)
    
    # 1. Атомарное обновление БД
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()
        cur.execute(
            "UPDATE commercial_artifacts SET status = 'PAID' WHERE id = ?",
            (order_id,)
        )
        conn.commit()

    # >>> VTR Gate 3: фиксация факта оплаты в evidence_log <<<
    if seal:
        evidence_payload = {
            "event": "PAYMENT_CONFIRMED",
            "artifact_id": order_id,
            "client": client,
            "amount": price,
            "currency": "KZT",
            "seal": seal,
            "source": "kaspi_gate.seal_and_certify",
            "timestamp": int(time.time()),
        }
        try:
            _ok = log_fact_to_evidence(
                act_id=f"PAY-ART-{seal}",
                node_id="TCH-20-KASPI",
                source="kaspi_gate",
                payload_dict=evidence_payload,
            )
            if _ok:
                print(f"[VTR] PAY-ART-{seal} записан в evidence_log", flush=True)
            else:
                print(f"[VTR] PAY-ART-{seal} уже в evidence_log (duplicate)", flush=True)
        except Exception as _e:
            # evidence — аудит; не блокируем оплату если упало
            print(f"[VTR][!] evidence_log failed for PAY-ART-{seal}: {_e}", flush=True)
    else:
        print(f"[VTR][!] seal пустой, evidence_log пропущен для order_id={order_id}", flush=True)
    # >>> /VTR Gate 3 <<<

    # 2. Мгновенная чеканка SVG сертификата (Алгоритм 0+0=1)
    cert_path = CERT_DIR / f"sovereign_cert_{order_id}.svg"
    # --- QR-верификация ---
    try:
        verify_url = f"http://{detect_lan_ip()}:8090/verify?order=A18-{order_id}"
        qr_b64 = make_qr_base64(verify_url, f"A18-{order_id}")
    except Exception as e:
        print(f"[!] QR не сгенерирован: {e}", flush=True)
        qr_b64 = ""
    qr_block = ""
    if qr_b64:
        qr_block = (
            f'<g transform="translate(595, 195)">'
            f'<rect x="0" y="0" width="140" height="140" fill="#ffffff" stroke="#eab308" stroke-width="1"/>'
            f'<image x="8" y="8" width="124" height="124" xlink:href="data:image/png;base64,{qr_b64}"/>'
            f'<text x="70" y="160" text-anchor="middle" fill="#eab308" font-size="10" font-family="monospace">QR-ВЕРИФИКАЦИЯ</text>'
            f'</g>'
        )
    svg_content = f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 800 600" width="100%" height="100%">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0a0a0c"/>
      <stop offset="100%" stop-color="#18181b"/>
    </linearGradient>
  </defs>
  <rect width="800" height="600" fill="url(#bg)" stroke="#eab308" stroke-width="4"/>
  <text x="400" y="80" text-anchor="middle" fill="#eab308" font-size="24" font-weight="bold" font-family="monospace">СУВЕРЕННЫЙ АРТЕФАКТ A18 // АНТИВАВИЛОН</text>
  <text x="400" y="130" text-anchor="middle" fill="#ffffff" font-size="16" font-family="monospace">МАТРИЦА СУВЕРЕНИТЕТА (0+0=1)</text>
  <line x1="100" y1="160" x2="700" y2="160" stroke="#3f3f46" stroke-width="1"/>
  
  <text x="120" y="220" fill="#a1a1aa" font-size="14" font-family="monospace">ОРДЕР ID:</text>
  <text x="260" y="220" fill="#ffffff" font-size="16" font-family="monospace">#{order_id}</text>
  
  <text x="120" y="270" fill="#a1a1aa" font-size="14" font-family="monospace">ДЕРЖАТЕЛЬ:</text>
  <text x="260" y="270" fill="#38bdf8" font-size="16" font-family="monospace">{client}</text>
  
  <text x="120" y="320" fill="#a1a1aa" font-size="14" font-family="monospace">НОМИНАЛ:</text>
  <text x="260" y="320" fill="#4ade80" font-size="16" font-family="monospace">{price} KZT [VERIFIED]</text>
  
  <text x="120" y="370" fill="#a1a1aa" font-size="14" font-family="monospace">ПЕЧАТЬ (SEAL):</text>
  <text x="260" y="370" fill="#eab308" font-size="14" font-family="monospace">{seal}</text>
  
  <rect x="100" y="440" width="600" height="80" fill="#27272a" rx="8" stroke="#52525b"/>
  <text x="400" y="485" text-anchor="middle" fill="#facc15" font-size="13" font-family="monospace">АКТИВИРОВАНО В РЕЕСТРЕ // ПОДТВЕРЖДЕНО КЛИРИНГОМ ЗА 1 СЕК</text>
{qr_block}
</svg>"""
    cert_path.write_text(svg_content, encoding="utf-8")
    print(f"[✔] Сертификат сгенерирован: {cert_path.name}", flush=True)

    # 3. Асинхронный бэкап казны (не блокирует процессор)
    backup_script = BASE_DIR / "scripts/backup_cluster.sh"
    if backup_script.exists():
        subprocess.Popen(["nice", "-n", "19", "bash", str(backup_script)])

def run_cycle():
    seen_ids = get_seen_ids()
    try:
        res = subprocess.run(["termux-notification-list"], capture_output=True, text=True, timeout=4)
        if res.returncode != 0:
            return
        notifications = json.loads(res.stdout)
    except Exception:
        return

    for n in notifications:
        notif_id = str(n.get("id", ""))
        if not notif_id or notif_id in seen_ids:
            continue

        pkg = n.get("packageName", "").lower()
        title = n.get("title", "")
        text = n.get("content", "")
        full_text = f"{title} {text}"

        if "kaspi" in pkg or "перевод" in full_text.lower() or "пополнение" in full_text.lower():
            pay = parse_kaspi_push(full_text)
            if pay and pay.get("is_refund"):
                print(f"[!] Возврат {pay['amount']} - не закрываем", flush=True)
            elif pay and pay["amount"] >= 5000:
                print(f"[*] Перехвачен платёж Kaspi: {pay['amount']} KZT", flush=True)
                with sqlite3.connect(DB_PATH) as conn:
                    conn.row_factory = sqlite3.Row
                    cur = conn.cursor()
                    
                    order = None
                    # Сначала ищем точное совпадение по динамической копейке/цене
                    if pay.get("seal_hint"):
                        order = cur.execute(
                            "SELECT * FROM commercial_artifacts WHERE status = 'ISSUED_UNPAID' AND seal LIKE ? LIMIT 1",
                            (f"%{pay['seal_hint']}%",)
                        ).fetchone()
                    
                    if not order:
                        order = cur.execute(
                            "SELECT * FROM commercial_artifacts WHERE status = 'ISSUED_UNPAID' AND price = ? LIMIT 1",
                            (pay["amount"],)
                        ).fetchone()

                    # FIX: убран фолбэк старейший ордер - чужой не закрываем
                    if not order:
                        try:
                            cur.execute("INSERT INTO kaspi_unclaimed (amount, raw, created_at) VALUES (?, ?, datetime('now'))", (pay["amount"], pay.get("raw","")[:500]))
                            conn.commit()
                        except Exception:
                            pass
                        print(f"[!] Kaspi unclaimed: {pay['amount']} - нет точного ордера", flush=True)
                        continue

                    if order:
                        seal_and_certify(order["id"], order["client"], order["seal"], order["price"])
                        # Уведомление в TG через Outbox (не блокирует)
                        try:
                            log_lead(
                                name=order["client"] or "Клиент Kaspi",
                                contact=str(order["seal"] or "")[:50],
                                tariff=f"Kaspi: заказ #{order['id']}",
                                amount=order["price"],
                                source="kaspi_gate"
                            )
                            # Быстрая попытка отправить сразу (в фоне, не ждём)
                            import subprocess as _sp
                            _sp.Popen(
                                ["timeout", "3", "python3",
                                 str(Path.home() / "AntiVavilon" / "scripts" / "tg_queue.py")],
                                stdout=_sp.DEVNULL, stderr=_sp.DEVNULL
                            )
                        except Exception as _e:
                            print(f"[!] TG notify failed (заказ сохранён): {_e}", flush=True)
                    else:
                        print(f"[!] Платёж {pay['amount']} KZT принят, но нет открытых ISSUED_UNPAID ордеров.", flush=True)
                        # Логируем «бесхозный» платёж — важно, чтобы не потерять деньги
                        try:
                            log_lead(
                                name="Платёж без ордера",
                                contact="kaspi_auto",
                                tariff="Неопознанный платёж Kaspi",
                                amount=pay["amount"],
                                source="kaspi_unclaimed"
                            )
                        except Exception as _e:
                            print(f"[!] TG notify failed: {_e}", flush=True)

        seen_ids.add(notif_id)

    save_seen_ids(seen_ids)

if __name__ == "__main__":
    import time
    print("[*] Kaspi Gateway Автопилот v2 запущен (интервал 15 сек)...", flush=True)
    while True:
        try:
            run_cycle()
        except Exception as e:
            print(f"[-] Ошибка цикла автопилота: {e}", flush=True)
        time.sleep(15)

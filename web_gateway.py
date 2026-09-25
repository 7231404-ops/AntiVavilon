#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import http.server
import socketserver
import urllib.parse
import sqlite3
import os
import re
import time
import subprocess
from datetime import datetime

PORT = 8080
DOCFLOW_DB = "a18_docflow.db"

RATE_LIMIT_STORE = {}
RATE_LIMIT_WINDOW = 60
MAX_REQUESTS_PER_WINDOW = 3

def is_rate_limited(ip: str) -> bool:
    now = time.time()
    timestamps = RATE_LIMIT_STORE.get(ip, [])
    timestamps = [t for t in timestamps if now - t < RATE_LIMIT_WINDOW]
    if len(timestamps) >= MAX_REQUESTS_PER_WINDOW:
        RATE_LIMIT_STORE[ip] = timestamps
        return True
    timestamps.append(now)
    RATE_LIMIT_STORE[ip] = timestamps
    return False

def sanitize_filename(name: str) -> str:
    cleaned = re.sub(r'[^a-zA-Z0-9а-яА-ЯёЁ\-_]', '_', name.strip())
    cleaned = re.sub(r'_+', '_', cleaned).strip('_')
    return cleaned[:48] if cleaned else "unnamed_lead"

def create_audit_preview(company: str, contact: str, bottleneck: str) -> str:
    safe_name = sanitize_filename(company)
    timestamp = datetime.now().strftime('%Y%m%d-%H%M%S')
    filename = f"preview_audit_{safe_name}_{timestamp}.txt"
    
    report = f"""================================================================================
           ПРЕДВАРИТЕЛЬНЫЙ АНАЛИТИЧЕСКИЙ СРЕЗ (DRAFT PREVIEW)
                      A18.SYSTEMS | СУВЕРЕННЫЙ АУДИТ
================================================================================
Заказчик (заявка): {company}
Контактные данные: {contact}
Дата регистрации: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
Статус документа: ОЗНАКОМИТЕЛЬНЫЙ ДРАФТ (НЕ ЯВЛЯЕТСЯ СЧЕТОМ НА ОПЛАТУ)
--------------------------------------------------------------------------------

1. ПЕРВИЧНАЯ ФИКСАЦИЯ УЗКОГО МЕСТА
• Заявленная проблематика: {bottleneck}
• Предварительный диагноз: Нарушение контура передачи управленческих данных.
• Операционный риск: Возникновение неучтенных кассовых и регламентных разрывов.

2. РЕКОМЕНДУЕМЫЙ ВЕКТОР ТРАНСФОРМАЦИИ «TO-BE»
• Развертывание регламентированного шлюза обработки входящих потоков.
• Персональная ответственность в сквозном реестре поручений.
• Ввод суверенной телеметрии 3 раза в день для первого лица.

--------------------------------------------------------------------------------
Юридическое примечание:
Данный документ носит сугубо аналитический характер. Финансовые обязательства 
возникают исключительно после подписания договора/публичной оферты и утверждения
технического задания сторонами.
================================================================================
"""
    with open(filename, "w", encoding="utf-8") as f:
        f.write(report)
    return filename

def notify_telegram(company: str, contact: str, bottleneck: str, client_ip: str):
    tg_token = os.environ.get("TG_BOT_TOKEN")
    tg_chat = os.environ.get("TG_CHAT_ID")
    if tg_token and tg_chat:
        msg = (
            f"⚡ НОВАЯ ВХОДЯЩАЯ ЗАЯВКА A18\n"
            f"IP источника: {client_ip}\n"
            f"Организация: {company}\n"
            f"Контакт: {contact}\n"
            f"Узкое место: {bottleneck}\n"
            f"Статус: Драфт (Инвойс НЕ выставлялся)"
        )
        encoded_msg = urllib.parse.quote_plus(msg)
        url = f"https://api.telegram.org/bot{tg_token}/sendMessage?chat_id={tg_chat}&text={encoded_msg}"
        cmd = ["curl", "-s", "-X", "GET", url]
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

class GatewayHandler(http.server.SimpleHTTPRequestHandler):
    def get_client_ip(self) -> str:
        forwarded = self.headers.get('X-Forwarded-For')
        if forwarded:
            return forwarded.split(',')[0].strip()
        return self.client_address[0]

    def do_POST(self):
        if self.path == '/submit_lead':
            client_ip = self.get_client_ip()

            if is_rate_limited(client_ip):
                self.send_error(429, "Too Many Requests. Rate limit exceeded.")
                return

            try:
                length = int(self.headers.get('content-length', 0))
                if length > 8192:
                    self.send_error(413, "Payload Too Large")
                    return

                body = self.rfile.read(length).decode('utf-8', errors='ignore')
                params = urllib.parse.parse_qs(body)

                if params.get('website_trap', [''])[0] != '':
                    self.send_error(400, "Spam Detected")
                    return

                raw_company = params.get('company', [''])[0]
                raw_contact = params.get('contact', [''])[0]
                raw_bottleneck = params.get('bottleneck', [''])[0]

                # Чистка кавычек и нормализация
                company = re.sub(r'[\"\'\\]', '', raw_company).strip()[:100]
                contact = raw_contact.strip()[:50]
                bottleneck = (raw_bottleneck.strip()[:500] or "Первичный запрос: детализация узкого места при согласовании ТЗ")

                if not company or not contact:
                    self.send_error(400, "Missing required fields")
                    return

                with sqlite3.connect(DOCFLOW_DB) as conn:
                    conn.execute("""
                        INSERT INTO web_leads (company, contact, bottleneck, status, created_at)
                        VALUES (?, ?, ?, 'NEW', ?)
                    """, (company, contact, bottleneck, datetime.now().strftime('%Y-%m-%d %H:%M:%S')))
                    conn.commit()

                create_audit_preview(company, contact, bottleneck)
                notify_telegram(company, contact, bottleneck, client_ip)

                self.send_response(200)
                self.send_header('Content-type', 'text/html; charset=utf-8')
                self.end_headers()
                resp = f"""<!DOCTYPE html><html><body style='background:#0a0a0e;color:#00ff66;font-family:sans-serif;text-align:center;padding:50px;'>
                <h2>Заявка принята в аналитический контур</h2>
                <p style='color:#bbb;'>Организация: {company}</p>
                <p style='color:#ffd700;'>Сформирован предварительный профиль разрывов. Счет не выставляется до согласования ТЗ.</p>
                <a href='/' style='color:#00ff66;text-decoration:none;border:1px solid #00ff66;padding:10px 20px;border-radius:4px;display:inline-block;margin-top:20px;'>Вернуться</a>
                </body></html>"""
                self.wfile.write(resp.encode('utf-8'))

            except Exception as e:
                self.send_error(500, f"Internal Error: {str(e)}")
        else:
            self.send_error(404)

if __name__ == '__main__':
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("", PORT), GatewayHandler) as httpd:
        httpd.serve_forever()

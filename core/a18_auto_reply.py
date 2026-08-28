import imaplib
import email
import os
import time
import smtplib
import json
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

# === КОНФИГУРАЦИЯ ===
MAILRU_USER = os.getenv('MAILRU_USER', 'tora_2002@xmail.ru')
MAILRU_PASS = os.getenv('MAILRU_PASS', 'HbmwcFCRTye6wtj4gJZi')
GMAIL_USER = os.getenv('GMAIL_USER', '7231404@gmail.com')
GMAIL_PASS = os.getenv('GMAIL_APP_PASS', '')
SMTP_SERVER = 'smtp.gmail.com'
SMTP_PORT = 587
LOG_FILE = 'storage/auto_reply_log.json'
TARGET_DOMAINS = ['arida.kz', '1cbit.kz', 'it-expert.kz', 'kazneft.kz', 'ktz.kz']
REPLY_SUBJECT = "Re: Ваш запрос к A18.SYSTEMS"
REPLY_BODY = """
Здравствуйте!

Спасибо за ваш интерес к решениям A18.SYSTEMS.

Мы готовы провести для вас 20-минутную презентацию нашего демо-стенда в любое удобное время. Вы сможете увидеть:
- ROI-калькулятор в действии;
- Управленческий контур A18 OS;
- Примеры успешных кейсов (ТЧЭ-20, Костанай-Транс).

Ссылка для предварительного ознакомления:
https://a18-radio.surge.sh

Готовы ответить на любые вопросы и согласовать время созвона.

С уважением,
Команда A18.SYSTEMS
"""

# === ФУНКЦИИ ===
def log_reply(to_addr, subject, status, note=""):
    entry = {
        "timestamp": datetime.now().isoformat(),
        "to": to_addr,
        "subject": subject,
        "status": status,
        "note": note
    }
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except Exception as e:
        print(f"⚠️ Ошибка записи лога: {e}")

def send_reply(from_addr, to_addr, subject, body, password):
    try:
        msg = MIMEMultipart()
        msg['From'] = from_addr
        msg['To'] = to_addr
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(from_addr, password)
        server.sendmail(from_addr, to_addr, msg.as_string())
        server.quit()
        log_reply(to_addr, subject, "success")
        return True
    except Exception as e:
        log_reply(to_addr, subject, "error", str(e))
        print(f"❌ Ошибка отправки ответа: {e}")
        return False

def check_account(user, password, host, service_name):
    if not user or not password:
        return
    try:
        mail = imaplib.IMAP4_SSL(host, 993)
        mail.login(user, password)
        mail.select('inbox')
        status, messages = mail.search(None, 'UNSEEN')
        email_ids = messages[0].split()

        if email_ids:
            for e_id in email_ids:
                res, msg_data = mail.fetch(e_id, '(RFC822)')
                for response_part in msg_data:
                    if isinstance(response_part, tuple):
                        msg = email.message_from_bytes(response_part[1])
                        from_header = msg.get('From', '')
                        reply_to = msg.get('Reply-To', from_header)
                        subject = msg.get('Subject', '')
                        if any(domain in from_header.lower() for domain in TARGET_DOMAINS):
                            print(f"📩 Обрабатываю письмо от {from_header}")
                            if send_reply(GMAIL_USER, reply_to, REPLY_SUBJECT, REPLY_BODY, GMAIL_PASS):
                                print(f"✅ Ответ отправлен на {reply_to}")
                            else:
                                print(f"⚠️ Не удалось отправить ответ на {reply_to}")
        mail.logout()
    except Exception as e:
        print(f"⚠️ {service_name} check error: {e}")

def run_loop():
    print("=== A18 AUTO-REPLY WATCHER STARTED ===")
    while True:
        check_account(MAILRU_USER, MAILRU_PASS, 'imap.mail.ru', 'MAIL.RU')
        check_account(GMAIL_USER, GMAIL_PASS, 'imap.gmail.com', 'GMAIL')
        time.sleep(300)
        print("⏳ Ожидание писем...")

if __name__ == '__main__':
    run_loop()

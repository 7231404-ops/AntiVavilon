import imaplib
import email
import os

MAILRU_USER = os.getenv('MAILRU_USER')
MAILRU_PASS = os.getenv('MAILRU_PASS')

TARGET_DOMAINS = ['arida.kz', '1cbit.kz', 'it-expert.kz']

def check_mailru():
    if not MAILRU_USER or not MAILRU_PASS:
        print("❌ Переменные MAILRU_USER и MAILRU_PASS не найдены!")
        return

    # Серверы для проверки: стандартный imap.mail.ru и imap.vk.com для xmail
    servers = ['imap.mail.ru', 'imap.vk.com']
    mail = None

    for server in servers:
        try:
            print(f"Попытка подключения к {server}...")
            mail = imaplib.IMAP4_SSL(server, 993)
            mail.login(MAILRU_USER, MAILRU_PASS)
            print(f"✅ Успешное подключение через {server}!")
            break
        except Exception as e:
            print(f"⚠️ Ошибка на {server}: {e}")
            mail = None

    if not mail:
        print("❌ Не удалось подключиться ни к одному из серверов IMAP.")
        return

    try:
        mail.select('inbox')
        status, messages = mail.search(None, 'UNSEEN')
        email_ids = messages[0].split()

        print("=== A18 MAIL.RU WATCHER STARTED ===")
        if email_ids:
            print(f"📩 Найдено новых необработанных писем: {len(email_ids)}")
            for e_id in email_ids:
                res, msg_data = mail.fetch(e_id, '(RFC822)')
                for response_part in msg_data:
                    if isinstance(response_part, tuple):
                        msg = email.message_from_bytes(response_part[1])
                        from_header = msg.get('From', '')
                        subject = msg.get('Subject', '')
                        print(f"-> Письмо от: {from_header} | Тема: {subject}")

                        if any(domain in from_header.lower() for domain in TARGET_DOMAINS):
                            print(f"🎯 ВНИМАНИЕ! Ответ от партнёра на Mail.ru: {from_header}")
        else:
            print("💤 Новых необработанных писем от партнёров на Mail.ru нет.")

        mail.logout()
    except Exception as e:
        print(f"❌ Ошибка во время чтения писем: {e}")

if __name__ == '__main__':
    check_mailru()

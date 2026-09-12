import imaplib
import email
import os

GMAIL_USER = os.getenv('GMAIL_USER')
GMAIL_PASS = os.getenv('GMAIL_APP_PASS')

TARGET_DOMAINS = ['arida.kz', '1cbit.kz', 'it-expert.kz']

def check_inbox():
    if not GMAIL_USER or not GMAIL_PASS:
        print("❌ Переменные GMAIL_USER и GMAIL_APP_PASS не найдены в окружении!")
        return

    try:
        mail = imaplib.IMAP4_SSL('imap.gmail.com')
        mail.login(GMAIL_USER, GMAIL_PASS)
        mail.select('inbox')

        status, messages = mail.search(None, 'UNSEEN')
        email_ids = messages[0].split()

        print("=== A18 GMAIL WATCHER STARTED ===")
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
                            print(f"🎯 ВНИМАНИЕ! Получен ответ от целевого партнёра: {from_header}")
        else:
            print("💤 Новых необработанных писем от партнёров нет.")
            
        mail.logout()
    except Exception as e:
        print(f"❌ Ошибка авторизации/подключения: {e}")

if __name__ == '__main__':
    check_inbox()

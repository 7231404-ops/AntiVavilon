import os
import time
import asyncio
from telethon import TelegramClient
from db_client import get_db_connection
from saas_sender_client import log_delivery

# Конфигурация API Telegram (получается на my.telegram.org)
API_ID = int(os.getenv("TELEGRAM_API_ID", "123456"))  # Замените на ваш API ID
API_HASH = os.getenv("TELEGRAM_API_HASH", "your_api_hash_here")  # Замените на ваш API HASH

# Текст коммерческого предложения
PROPOSAL_TEXT = """Здравия! Мы запускаем суверенную экосистему автоматизации бизнеса A18.SYSTEMS. 
Если вам интересен контроль процессов с эффективностью алгоритма 0+0=1, напишите нам."""

async def send_proposal_to_leads():
    print("[*] Запуск коммерческого автосендера A18.SYSTEMS...")
    
    conn = get_db_connection()
    if not conn:
        print("[-] Ошибка подключения к базе данных.")
        return
        
    try:
        cur = conn.cursor()
        # Выбираем лидов, которым еще не отправляли сообщения (нет записей в delivery_logs)
        query = """
            SELECT cl.id, cl.username, cl.telegram_id 
            FROM captured_leads cl
            LEFT JOIN delivery_logs dl ON cl.id = dl.lead_id
            WHERE dl.id IS NULL;
        """
        cur.execute(query)
        leads = cur.fetchall()
        
        if not leads:
            print("[+] Все лиды из базы данных уже обработаны. Рассылка не требуется.")
            return
            
        print(f"[+] Найдено новых лидов для отправки: {len(leads)}")
        
        # Инициализируем клиент Telethon
        # Сессия сохраняется локально в файле 'saas_session.session'
        async with TelegramClient('saas_session', API_ID, API_HASH) as client:
            for lead_id, username, tg_id in leads:
                target = username if username else tg_id
                print(f"[*] Отправка сообщения лиду {target} (ID: {lead_id})...")
                
                try:
                    # Отправляем сообщение
                    await client.send_message(target, PROPOSAL_TEXT)
                    print(f"[+] Сообщение успешно доставлено лиду {target}!")
                    
                    # Логируем успех в БД
                    log_delivery(lead_id, "SENT")
                    
                    # Защитная пауза "анти-шторм" (в секундах) для обхода спам-фильтров Telegram
                    await asyncio.sleep(15) 
                    
                except Exception as e:
                    error_msg = str(e)
                    print(f"[-] Ошибка отправки лиду {target}: {error_msg}")
                    # Логируем ошибку в БД
                    log_delivery(lead_id, "FAILED", error_msg)
                    await asyncio.sleep(5)
                    
    except Exception as e:
        print(f"[-] Системная ошибка автосендера: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    # Запуск асинхронного процесса
    asyncio.run(send_proposal_to_leads())

import asyncio
from datetime import datetime, timedelta
import database

ADMIN_ID = 1853566764

async def reports_scheduler(bot):
    while True:
        now = datetime.now()
        target_hours = [9, 15, 21]
        next_report = None
        for hour in target_hours:
            target_time = now.replace(hour=hour, minute=0, second=0, microsecond=0)
            if target_time > now:
                next_report = target_time
                break
        if not next_report:
            next_report = (now + timedelta(days=1)).replace(hour=9, minute=0, second=0, microsecond=0)
        
        await asyncio.sleep((next_report - now).total_seconds())
        
        count, total = database.get_audit_data()
        try:
            await bot.send_message(
                ADMIN_ID, 
                f"🔔 *АВТО-ОТЧЕТ ХРОНОС*\n\n📊 Сводный Аудит:\nСделок в базе: {count}\nФинансовый потенциал: {total} ₸",
                parse_mode="Markdown"
            )
        except Exception:
            pass

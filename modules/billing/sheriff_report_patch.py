import re
import sqlite3

DB_PATH = "/data/data/com.termux/files/home/billing.db"

def get_financial_summary():
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.cursor()
        
        # Общая статистика по транзакциям
        cur.execute("""
            SELECT 
                COUNT(id),
                COALESCE(SUM(CAST(amount_charged AS REAL)), 0.0)
            FROM transactions;
        """)
        total_reqs, total_rev = cur.fetchone()
        
        # Активные аккаунты
        cur.execute("SELECT COUNT(*), COALESCE(SUM(CAST(balance AS REAL)), 0.0) FROM accounts;")
        total_accs, total_deposits = cur.fetchone()
        
        # Топ-3 последних списания
        cur.execute("""
            SELECT user_id, amount_charged, operation, timestamp 
            FROM transactions 
            ORDER BY id DESC LIMIT 3;
        """)
        recent_txs = cur.fetchall()
        
    report = (
        f"📊 <b>ФИНАНСОВЫЙ АУДИТ И AI-ТЕЛЕМЕТРИЯ</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"👥 Клиентских аккаунтов: <b>{total_accs}</b>\n"
        f"💰 Совокупный депозит: <b>${total_deposits:.4f}</b>\n"
        f"⚡ Всего AI-запросов: <b>{total_reqs}</b>\n"
        f"📈 Выручка шлюза: <b>${total_rev:.6f}</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"🕒 <b>Последние транзакции:</b>\n"
    )
    
    if recent_txs:
        for tx in recent_txs:
            report += f"• <code>{tx[3][11:19]}</code> | UID: <code>{tx[0]}</code> | <b>-${float(tx[1]):.6f}</b> ({tx[2]})\n"
    else:
        report += "• Транзакций пока нет\n"
        
    return report

if __name__ == "__main__":
    print(get_financial_summary())

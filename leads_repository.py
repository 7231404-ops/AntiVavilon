"""
Модуль: leads_repository.py
Каталог: ~/AntiVavilon/
Назначение: Управление выборкой и обновлением статусов контактов в SQLite (leads.db).
"""

from datetime import datetime, timedelta
import os
import sqlite3

# Путь к файлу базы данных SQLite
DB_PATH = os.path.expanduser('~/AntiVavilon/leads.db')


def get_db_connection():
    """Создаёт и возвращает соединение с базой данных SQLite."""
    conn = sqlite3.connect(DB_PATH)
    # Row позволяет обращаться к полям по именам колонок, как в словаре (row['company'])
    conn.row_factory = sqlite3.Row
    return conn


def get_leads_to_process(limit: int = 3, cooldown_hours: int = 24) -> list:
    """
    Выбирает лиды для отправки сообщений.
    Учитывает статус и исключает контакты, если с момента последней попытки
    прошло меньше cooldown_hours часов.
    """
    cutoff_time = (datetime.now() - timedelta(hours=cooldown_hours)).strftime("%Y-%m-%d %H:%M:%S")

    query = """
        SELECT id, company, telegram_nick, status, last_action_at
        FROM leads
        WHERE status IN ('sent_offer', 'sent offer', 'replied')
          AND (last_action_at IS NULL OR last_action_at < ?)
        ORDER BY id ASC
        LIMIT ?;
    """

    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, (cutoff_time, limit))
        rows = cursor.fetchall()
        return [dict(row) for row in rows]


def update_lead_status(lead_id: int, new_status: str):
    """
    Обновляет статус контакта и записывает текущее время действия.
    """
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    query = """
        UPDATE leads
        SET status = ?, last_action_at = ?
        WHERE id = ?;
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, (new_status, now_str, lead_id))
        conn.commit()


def get_leads_summary() -> dict:
    """
    Возвращает словарь со статистикой количества контактов по каждому статусу.
    Если таблица ещё не создана, возвращает пустой словарь.
    """
    if not os.path.exists(DB_PATH):
        return {}

    query = """
        SELECT status, COUNT(*) as total
        FROM leads
        GROUP BY status;
    """
    summary = {}
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query)
            for row in cursor.fetchall():
                summary[row['status']] = row['total']
    except sqlite3.OperationalError:
        # Срабатывает, если файл базы есть, но таблицы leads внутри ещё нет
        return {}
    return summary

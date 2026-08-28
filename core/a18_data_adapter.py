#!/usr/bin/env python3

import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "data" / "mustang_depot.db"


def query_count(conn, table):

    try:
        cur = conn.execute(
            f"SELECT COUNT(*) FROM {table}"
        )
        return cur.fetchone()[0]

    except Exception:
        return 0


def get_table_preview(conn, table):

    try:
        cur = conn.execute(
            f"SELECT * FROM {table} LIMIT 5"
        )

        rows = cur.fetchall()

        return rows

    except Exception:
        return []


def build_context():

    conn = sqlite3.connect(DB_PATH)

    context = {}

    tables = [
        "enterprises",
        "clients",
        "deals",
        "pipeline",
        "gsm_inventory",
        "fuel_finance",
        "gsm_movements",
        "fuel_writeoffs",
        "acts",
        "event_log"
    ]


    for table in tables:

        context[table] = {
            "count": query_count(
                conn,
                table
            ),
            "sample": get_table_preview(
                conn,
                table
            )
        }


    conn.close()

    return context



def context_to_text():

    data = build_context()

    text = """
A18.SYSTEMS DATA CONTEXT

Источник:
Mustang Core Database

"""


    for table, info in data.items():

        text += f"""

Таблица: {table}
Количество записей: {info['count']}

Примеры:
{info['sample']}

"""


    return text



if __name__ == "__main__":

    print("=== A18 DATA ADAPTER TEST ===")

    print(
        context_to_text()
    )

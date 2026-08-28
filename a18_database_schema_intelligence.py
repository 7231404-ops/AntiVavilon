#!/usr/bin/env python3

"""
A18 Database Schema Intelligence V1.0

Discovers real database structure.

OPERATIONAL
"""

import json
import sqlite3
from pathlib import Path
from datetime import datetime


DB = Path(
    "data/mustang_depot.db"
)


def inspect():

    result = []

    conn = sqlite3.connect(DB)
    cur = conn.cursor()

    cur.execute(
        """
        SELECT name
        FROM sqlite_master
        WHERE type='table'
        """
    )

    tables = [
        x[0]
        for x in cur.fetchall()
    ]


    for table in tables:

        cur.execute(
            f"PRAGMA table_info({table})"
        )

        columns = []

        for col in cur.fetchall():

            columns.append({
                "name": col[1],
                "type": col[2]
            })


        result.append({

            "table":
                table,

            "columns":
                columns

        })


    conn.close()


    return {

        "system":
            "A18.SYSTEMS",

        "module":
            "Database Schema Intelligence V1.0",

        "time":
            datetime.now().isoformat(),

        "database":
            str(DB),

        "tables":
            result

    }



if __name__ == "__main__":

    print(
        json.dumps(
            inspect(),
            ensure_ascii=False,
            indent=2
        )
    )

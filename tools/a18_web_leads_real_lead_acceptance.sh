#!/data/data/com.termux/files/usr/bin/bash

set -Eeuo pipefail
umask 077

PREFIX="${PREFIX:-/data/data/com.termux/files/usr}"
PROJECT="$HOME/AntiVavilon"
SERVICE="a18-web-leads"
TARGET="$PREFIX/var/service/$SERVICE"

RUNTIME="$PROJECT/runtime"
DOWNLOADS="$HOME/storage/downloads"

STAMP="$(date +%Y%m%d_%H%M%S)"
MARKER="A18-REAL-LEAD-${STAMP}"

STATE_DIR="$RUNTIME/real_lead_acceptance_${STAMP}"
REPORT="$DOWNLOADS/A18_WEB_LEADS_REAL_LEAD_${STAMP}.txt"
DISCOVERY="$STATE_DIR/discovery.json"
DB_LIST="$STATE_DIR/databases.txt"
MATCH_RESULT="$STATE_DIR/database_match.json"
FINAL_EVIDENCE="$RUNTIME/a18_web_leads_real_lead_release_${STAMP}.json"

WAIT_SECONDS=600
SCAN_INTERVAL=10

mkdir -p "$STATE_DIR" "$RUNTIME" "$DOWNLOADS"

extract_main_pid() {
    printf '%s\n' "$1" |
        cut -d';' -f1 |
        sed -n 's/.*(pid \([0-9][0-9]*\)).*/\1/p'
}

latest_file() {
    local root="$1"
    local pattern="$2"

    find -L "$root" \
        -maxdepth 1 \
        -type f \
        -name "$pattern" \
        -printf '%T@ %p\n' 2>/dev/null |
        sort -nr |
        sed -n '1{s/^[^ ]* //;p;}'
}

fail() {
    echo
    echo "REAL_LEAD_ACCEPTANCE=FAIL"
    echo "REASON=$*"
    echo "REPORT=$REPORT"
    echo "STATE_DIR=$STATE_DIR"
    exit 1
}

exec > >(tee "$REPORT") 2>&1

echo "============================================"
echo " A18 WEB LEADS — REAL LEAD ACCEPTANCE"
echo "============================================"
date
echo

[ -d "$TARGET" ] ||
    fail "service directory not found: $TARGET"

STATUS_INITIAL="$(sv status "$TARGET" 2>&1)"
PID_INITIAL="$(extract_main_pid "$STATUS_INITIAL")"

echo "SERVICE_STATUS_INITIAL=$STATUS_INITIAL"
echo "MAIN_PID_INITIAL=${PID_INITIAL:-NONE}"

[ -n "$PID_INITIAL" ] ||
    fail "main PID not detected"

kill -0 "$PID_INITIAL" 2>/dev/null ||
    fail "main process is not alive"

LATEST_E2E_JSON="$(
    latest_file "$RUNTIME" 'a18_web_leads_e2e_*.json'
)"

[ -n "$LATEST_E2E_JSON" ] ||
    fail "latest E2E JSON not found"

[ -s "$LATEST_E2E_JSON" ] ||
    fail "latest E2E JSON is empty"

JSON_FILE="$LATEST_E2E_JSON" \
PROJECT="$PROJECT" \
DISCOVERY="$DISCOVERY" \
DB_LIST="$DB_LIST" \
python3 - <<'PY'
import json
import os
import re
from pathlib import Path

json_file = Path(os.environ["JSON_FILE"])
project = Path(os.environ["PROJECT"])
discovery_file = Path(os.environ["DISCOVERY"])
db_list_file = Path(os.environ["DB_LIST"])

data = json.loads(
    json_file.read_text(
        encoding="utf-8",
        errors="strict",
    )
)

urls = set()
database_candidates = set()

url_re = re.compile(r"https?://[^\s\"'<>]+")

database_suffixes = (
    ".db",
    ".sqlite",
    ".sqlite3",
)


def inspect_string(value: str) -> None:
    for url in url_re.findall(value):
        urls.add(url.rstrip(".,);]"))

    lowered = value.lower()

    if lowered.endswith(database_suffixes):
        candidate = Path(value).expanduser()

        if not candidate.is_absolute():
            candidate = project / candidate

        database_candidates.add(candidate)


def walk(value) -> None:
    if isinstance(value, dict):
        for key, item in value.items():
            if isinstance(key, str):
                inspect_string(key)

            walk(item)

    elif isinstance(value, list):
        for item in value:
            walk(item)

    elif isinstance(value, str):
        inspect_string(value)


walk(data)

fallback_urls = {
    "https://a18-systems-kz.surge.sh",
}

urls.update(fallback_urls)

search_roots = [
    project / "data",
    project,
]

pruned_names = {
    ".git",
    ".venv",
    ".venv-core",
    "node_modules",
    "backups",
    "__pycache__",
}

for root in search_roots:
    if not root.exists():
        continue

    root_depth = len(root.parts)

    for current, directories, files in os.walk(root):
        current_path = Path(current)

        directories[:] = [
            directory
            for directory in directories
            if directory not in pruned_names
        ]

        if len(current_path.parts) - root_depth > 4:
            directories[:] = []
            continue

        for filename in files:
            lowered = filename.lower()

            if lowered.endswith(database_suffixes):
                database_candidates.add(
                    current_path / filename
                )

databases = sorted(
    {
        path.resolve()
        for path in database_candidates
        if path.is_file()
    },
    key=lambda path: str(path),
)

payload = {
    "source_e2e_json": str(json_file),
    "urls": sorted(urls),
    "databases": [str(path) for path in databases],
}

discovery_file.write_text(
    json.dumps(
        payload,
        ensure_ascii=False,
        indent=2,
    ) + "\n",
    encoding="utf-8",
)

db_list_file.write_text(
    "".join(f"{path}\n" for path in databases),
    encoding="utf-8",
)

print(f"DISCOVERED_URLS={len(payload['urls'])}")
print(f"DISCOVERED_DATABASES={len(databases)}")

for url in payload["urls"]:
    print(f"PUBLIC_URL={url}")

for path in databases:
    print(f"DATABASE={path}")
PY

[ -s "$DB_LIST" ] ||
    fail "no SQLite databases discovered"

echo
echo "============================================"
echo " КОНТРОЛЬНАЯ ЗАЯВКА"
echo "============================================"
echo
echo "Открой сайт с другого телефона или через внешний браузер:"
echo
echo "  https://a18-systems-kz.surge.sh"
echo
echo "Заполни форму только один раз."
echo
echo "Рекомендуемые значения:"
echo
echo "  Имя: Сергей"
echo "  Компания: A18 CONTROL"
echo "  Телефон: свой действующий номер"
echo
echo "В поле сообщения вставь ТОЧНО:"
echo
echo "  TEST — НЕ КЛИЕНТ — $MARKER"
echo
echo "CONTROL_MARKER=$MARKER"
echo
echo "После отправки ничего в Termux нажимать не нужно."
echo "Скрипт уже ждёт запись в базе."
echo

START_TIME="$(date +%s)"
NEXT_STATUS=0
FOUND=0

while :; do
    NOW="$(date +%s)"
    ELAPSED=$((NOW - START_TIME))

    if [ "$ELAPSED" -ge "$WAIT_SECONDS" ]; then
        break
    fi

    if [ "$ELAPSED" -ge "$NEXT_STATUS" ]; then
        echo "WAITING_FOR_REAL_LEAD elapsed=${ELAPSED}s marker=$MARKER"
        NEXT_STATUS=$((ELAPSED + 30))
    fi

    if MARKER="$MARKER" \
       DB_LIST="$DB_LIST" \
       RESULT="$MATCH_RESULT" \
       python3 - <<'PY'
import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

marker = os.environ["MARKER"]
db_list = Path(os.environ["DB_LIST"])
result_file = Path(os.environ["RESULT"])

paths = [
    Path(line.strip())
    for line in db_list.read_text(
        encoding="utf-8",
        errors="replace",
    ).splitlines()
    if line.strip()
]

matches = []
errors = []


def quote_identifier(value: str) -> str:
    return '"' + value.replace('"', '""') + '"'


for db_path in paths:
    try:
        connection = sqlite3.connect(
            f"file:{db_path}?mode=ro",
            uri=True,
            timeout=2,
        )

        connection.execute("PRAGMA query_only=ON")

        tables = [
            row[0]
            for row in connection.execute(
                """
                SELECT name
                FROM sqlite_master
                WHERE type = 'table'
                  AND name NOT LIKE 'sqlite_%'
                ORDER BY name
                """
            )
        ]

        for table in tables:
            try:
                columns = [
                    row[1]
                    for row in connection.execute(
                        f"PRAGMA table_info({quote_identifier(table)})"
                    )
                ]

                if not columns:
                    continue

                conditions = [
                    f"CAST({quote_identifier(column)} AS TEXT) LIKE ?"
                    for column in columns
                ]

                parameters = [
                    f"%{marker}%"
                    for _ in columns
                ]

                sql = (
                    f"SELECT rowid, * "
                    f"FROM {quote_identifier(table)} "
                    f"WHERE {' OR '.join(conditions)} "
                    f"LIMIT 5"
                )

                try:
                    cursor = connection.execute(
                        sql,
                        parameters,
                    )
                    rows = cursor.fetchall()
                    description = [
                        item[0]
                        for item in cursor.description
                    ]

                except sqlite3.OperationalError:
                    sql = (
                        f"SELECT * "
                        f"FROM {quote_identifier(table)} "
                        f"WHERE {' OR '.join(conditions)} "
                        f"LIMIT 5"
                    )

                    cursor = connection.execute(
                        sql,
                        parameters,
                    )
                    rows = cursor.fetchall()
                    description = [
                        item[0]
                        for item in cursor.description
                    ]

                for row in rows:
                    marker_columns = []

                    for column, value in zip(
                        description,
                        row,
                    ):
                        if value is None:
                            continue

                        try:
                            rendered = str(value)
                        except Exception:
                            continue

                        if marker in rendered:
                            marker_columns.append(column)

                    matches.append(
                        {
                            "database": str(db_path),
                            "table": table,
                            "row_reference": (
                                row[0]
                                if description
                                and description[0] == "rowid"
                                else None
                            ),
                            "marker_columns": marker_columns,
                        }
                    )

            except Exception as exc:
                errors.append(
                    {
                        "database": str(db_path),
                        "table": table,
                        "error": str(exc),
                    }
                )

        connection.close()

    except Exception as exc:
        errors.append(
            {
                "database": str(db_path),
                "error": str(exc),
            }
        )

payload = {
    "marker": marker,
    "found": bool(matches),
    "checked_at_utc": datetime.now(
        timezone.utc
    ).isoformat(),
    "matches": matches,
    "scan_errors": errors,
}

result_file.write_text(
    json.dumps(
        payload,
        ensure_ascii=False,
        indent=2,
        default=str,
    ) + "\n",
    encoding="utf-8",
)

if matches:
    print(
        f"DATABASE_MARKER_FOUND=PASS "
        f"matches={len(matches)}"
    )
    raise SystemExit(0)

raise SystemExit(3)
PY
    then
        FOUND=1
        break
    fi

    sleep "$SCAN_INTERVAL"
done

if [ "$FOUND" -ne 1 ]; then
    echo
    echo "CONTROL_MARKER_NOT_FOUND=$MARKER"

    if [ -s "$MATCH_RESULT" ]; then
        cat "$MATCH_RESULT"
    fi

    fail "control lead did not appear in discovered databases within ${WAIT_SECONDS}s"
fi

echo
echo "=== DATABASE MATCH ==="
cat "$MATCH_RESULT"

STATUS_FINAL="$(sv status "$TARGET" 2>&1)"
PID_FINAL="$(extract_main_pid "$STATUS_FINAL")"

echo
echo "SERVICE_STATUS_FINAL=$STATUS_FINAL"
echo "MAIN_PID_FINAL=${PID_FINAL:-NONE}"

[ "$PID_INITIAL" = "$PID_FINAL" ] ||
    fail "service restarted during real lead test: $PID_INITIAL -> $PID_FINAL"

kill -0 "$PID_FINAL" 2>/dev/null ||
    fail "service process is not alive after real lead test"

MARKER="$MARKER" \
PID="$PID_FINAL" \
STATUS="$STATUS_FINAL" \
MATCH_RESULT="$MATCH_RESULT" \
SOURCE_E2E="$LATEST_E2E_JSON" \
EVIDENCE="$FINAL_EVIDENCE" \
python3 - <<'PY'
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path


def sha256(path: Path) -> str:
    digest = hashlib.sha256()

    with path.open("rb") as stream:
        for block in iter(
            lambda: stream.read(1024 * 1024),
            b"",
        ):
            digest.update(block)

    return digest.hexdigest()


match_result = Path(os.environ["MATCH_RESULT"])
source_e2e = Path(os.environ["SOURCE_E2E"])
evidence = Path(os.environ["EVIDENCE"])

match_payload = json.loads(
    match_result.read_text(
        encoding="utf-8",
        errors="strict",
    )
)

if not match_payload.get("found"):
    raise SystemExit(
        "REAL_LEAD_EVIDENCE=FAIL marker not found"
    )

payload = {
    "service": "a18-web-leads",
    "decision": "REAL_LEAD_ACCEPTED",
    "real_lead_acceptance": "PASS",
    "marker": os.environ["MARKER"],
    "main_pid": int(os.environ["PID"]),
    "service_status": os.environ["STATUS"],
    "accepted_at_utc": datetime.now(
        timezone.utc
    ).isoformat(),
    "database_matches": match_payload["matches"],
    "evidence": {
        "database_match": {
            "path": str(match_result),
            "bytes": match_result.stat().st_size,
            "sha256": sha256(match_result),
        },
        "source_e2e": {
            "path": str(source_e2e),
            "bytes": source_e2e.stat().st_size,
            "sha256": sha256(source_e2e),
        },
    },
}

temporary = evidence.with_name(
    evidence.name + ".tmp"
)

temporary.write_text(
    json.dumps(
        payload,
        ensure_ascii=False,
        indent=2,
    ) + "\n",
    encoding="utf-8",
)

temporary.replace(evidence)

print("REAL_LEAD_EVIDENCE_VALID=PASS")
print(f"REAL_LEAD_EVIDENCE={evidence}")
PY

echo
echo "============================================"
echo " REAL LEAD ACCEPTANCE RESULT"
echo "============================================"
echo
echo "CONTROL_MARKER=$MARKER"
echo "EXTERNAL_FORM_SUBMISSION=PASS"
echo "DATABASE_CAPTURE=PASS"
echo "MAIN_PROCESS_STABILITY=PASS"
echo "REAL_LEAD_EVIDENCE_VALID=PASS"
echo "REAL_LEAD_ACCEPTANCE=PASS"
echo "PRODUCTION_PATH=VERIFIED"
echo "REPORT=$REPORT"
echo "EVIDENCE=$FINAL_EVIDENCE"

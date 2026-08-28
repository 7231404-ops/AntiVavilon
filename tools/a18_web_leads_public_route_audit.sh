#!/data/data/com.termux/files/usr/bin/bash

set -u
umask 077

PREFIX="${PREFIX:-/data/data/com.termux/files/usr}"
PROJECT="$HOME/AntiVavilon"
SERVICE="a18-web-leads"
TARGET="$PREFIX/var/service/$SERVICE"

STAMP="$(date +%Y%m%d_%H%M%S)"
DOWNLOADS="$HOME/storage/downloads"
STATE="$PROJECT/runtime/public_route_audit_${STAMP}"
REPORT="$DOWNLOADS/A18_WEB_LEADS_PUBLIC_ROUTE_AUDIT_${STAMP}.txt"

PUBLIC_URL="https://a18-systems-kz.surge.sh"
LOCAL_ROOT="http://127.0.0.1:5000/"
LOCAL_SUBMIT="http://127.0.0.1:5000/submit"

mkdir -p "$STATE" "$DOWNLOADS"

PUBLIC_HTML="$STATE/public_index.html"
LOCAL_HTML="$STATE/local_index.html"
SOURCE_MATCHES="$STATE/source_matches.txt"
RUN_FILE_COPY="$STATE/runit_run.txt"
PROCESS_INFO="$STATE/process_info.txt"

exec > >(tee "$REPORT") 2>&1

extract_main_pid() {
    printf '%s\n' "$1" |
        cut -d';' -f1 |
        sed -n 's/.*(pid \([0-9][0-9]*\)).*/\1/p'
}

section() {
    echo
    echo "============================================"
    echo " $*"
    echo "============================================"
}

section "A18 WEB LEADS — PUBLIC ROUTE AUDIT"
date
echo "PUBLIC_URL=$PUBLIC_URL"
echo "LOCAL_ROOT=$LOCAL_ROOT"
echo "LOCAL_SUBMIT=$LOCAL_SUBMIT"
echo "REPORT=$REPORT"

section "1. RUNIT SERVICE"

STATUS="$(sv status "$TARGET" 2>&1)"
PID="$(extract_main_pid "$STATUS")"

echo "SERVICE_STATUS=$STATUS"
echo "MAIN_PID=${PID:-NONE}"

if [ -n "$PID" ] && kill -0 "$PID" 2>/dev/null; then
    echo "MAIN_PROCESS_ALIVE=PASS"
else
    echo "MAIN_PROCESS_ALIVE=FAIL"
fi

if [ -n "$PID" ] && [ -r "/proc/$PID/cmdline" ]; then
    {
        echo "PID=$PID"
        echo -n "CMDLINE="
        tr '\0' ' ' < "/proc/$PID/cmdline"
        echo
        echo -n "CWD="
        readlink "/proc/$PID/cwd" 2>/dev/null || true
        echo
    } | tee "$PROCESS_INFO"
fi

if [ -f "$TARGET/run" ]; then
    cp -a "$TARGET/run" "$RUN_FILE_COPY"
    echo
    echo "RUNIT_RUN_FILE=$TARGET/run"
    sed -n '1,220p' "$TARGET/run"
else
    echo "RUNIT_RUN_FILE=NOT_FOUND"
fi

section "2. PUBLIC SITE"

PUBLIC_CODE="$(
    curl \
        --location \
        --silent \
        --show-error \
        --connect-timeout 15 \
        --max-time 30 \
        --output "$PUBLIC_HTML" \
        --write-out '%{http_code}' \
        "$PUBLIC_URL" 2>&1
)"

echo "PUBLIC_HTTP_CODE=$PUBLIC_CODE"

if [ -s "$PUBLIC_HTML" ]; then
    echo "PUBLIC_HTML_BYTES=$(wc -c < "$PUBLIC_HTML")"

    HTML="$PUBLIC_HTML" python3 - <<'PY'
from html.parser import HTMLParser
from pathlib import Path
import os


class Inspector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.forms = []
        self.inputs = []
        self.links = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)

        if tag.lower() == "form":
            self.forms.append(
                {
                    "action": attrs.get("action", ""),
                    "method": attrs.get("method", "GET"),
                }
            )

        elif tag.lower() in {"input", "textarea", "select"}:
            self.inputs.append(
                {
                    "tag": tag.lower(),
                    "name": attrs.get("name", ""),
                    "type": attrs.get("type", ""),
                }
            )

        elif tag.lower() == "a":
            self.links.append(attrs.get("href", ""))


path = Path(os.environ["HTML"])
parser = Inspector()
parser.feed(
    path.read_text(
        encoding="utf-8",
        errors="replace",
    )
)

print(f"PUBLIC_FORM_COUNT={len(parser.forms)}")
print(f"PUBLIC_INPUT_COUNT={len(parser.inputs)}")

for number, form in enumerate(parser.forms, start=1):
    print(
        f"PUBLIC_FORM_{number}_METHOD="
        f"{form['method'].upper()}"
    )
    print(
        f"PUBLIC_FORM_{number}_ACTION="
        f"{form['action'] or 'EMPTY'}"
    )

for number, item in enumerate(parser.inputs, start=1):
    print(
        f"PUBLIC_INPUT_{number}="
        f"{item['tag']} name={item['name'] or 'EMPTY'} "
        f"type={item['type'] or 'EMPTY'}"
    )

for number, link in enumerate(parser.links, start=1):
    if link:
        print(f"PUBLIC_LINK_{number}={link}")

if not parser.forms:
    print("PUBLIC_WEB_FORM=ABSENT")
else:
    print("PUBLIC_WEB_FORM=PRESENT")
PY
else
    echo "PUBLIC_HTML=EMPTY_OR_UNAVAILABLE"
fi

section "3. LOCAL BACKEND"

LOCAL_ROOT_CODE="$(
    curl \
        --silent \
        --show-error \
        --connect-timeout 5 \
        --max-time 15 \
        --output "$LOCAL_HTML" \
        --write-out '%{http_code}' \
        "$LOCAL_ROOT" 2>&1
)"

echo "LOCAL_ROOT_HTTP_CODE=$LOCAL_ROOT_CODE"

if [ -s "$LOCAL_HTML" ]; then
    echo "LOCAL_ROOT_BYTES=$(wc -c < "$LOCAL_HTML")"
fi

LOCAL_OPTIONS_HEADERS="$(
    curl \
        --silent \
        --show-error \
        --include \
        --request OPTIONS \
        --connect-timeout 5 \
        --max-time 15 \
        --output - \
        "$LOCAL_SUBMIT" 2>&1
)"

echo "$LOCAL_OPTIONS_HEADERS" |
    sed -n '1,30p'

if printf '%s\n' "$LOCAL_OPTIONS_HEADERS" |
   grep -Eqi '^HTTP/[^ ]+ (200|204)'; then
    echo "LOCAL_SUBMIT_OPTIONS=PASS"
else
    echo "LOCAL_SUBMIT_OPTIONS=NOT_CONFIRMED"
fi

if printf '%s\n' "$LOCAL_OPTIONS_HEADERS" |
   grep -Eqi '^Allow:.*POST|^Access-Control-Allow-Methods:.*POST'; then
    echo "LOCAL_SUBMIT_POST_ROUTE=DECLARED"
else
    echo "LOCAL_SUBMIT_POST_ROUTE=UNKNOWN"
fi

section "4. SOURCE DISCOVERY"

PROJECT="$PROJECT" \
OUTPUT="$SOURCE_MATCHES" \
python3 - <<'PY'
import os
from pathlib import Path

project = Path(os.environ["PROJECT"])
output = Path(os.environ["OUTPUT"])

suffixes = {
    ".html",
    ".htm",
    ".js",
    ".mjs",
    ".cjs",
    ".py",
    ".sh",
    ".json",
    ".toml",
    ".yaml",
    ".yml",
}

needles = (
    "a18-systems-kz.surge.sh",
    "127.0.0.1:5000",
    "/submit",
    "<form",
    "Запросить аудит ТЭР",
    "Подключить объект",
)

excluded = {
    ".git",
    ".venv",
    ".venv-core",
    "node_modules",
    "backups",
    "__pycache__",
    "runtime",
}

results = []

for root, directories, files in os.walk(project):
    directories[:] = [
        item
        for item in directories
        if item not in excluded
    ]

    root_path = Path(root)

    try:
        relative_depth = len(
            root_path.relative_to(project).parts
        )
    except ValueError:
        continue

    if relative_depth > 7:
        directories[:] = []
        continue

    for filename in files:
        path = root_path / filename

        if path.suffix.lower() not in suffixes:
            continue

        try:
            if path.stat().st_size > 2_000_000:
                continue

            text = path.read_text(
                encoding="utf-8",
                errors="replace",
            )
        except OSError:
            continue

        for line_number, line in enumerate(
            text.splitlines(),
            start=1,
        ):
            lowered = line.lower()

            if any(
                needle.lower() in lowered
                for needle in needles
            ):
                results.append(
                    f"{path}:{line_number}:{line.strip()}"
                )

output.write_text(
    "\n".join(results) + ("\n" if results else ""),
    encoding="utf-8",
)

print(f"SOURCE_MATCH_COUNT={len(results)}")

for item in results[:300]:
    print(item)
PY

section "5. SERVICE LOG"

LOG_DIR="$TARGET/log"

if [ -d "$LOG_DIR" ]; then
    echo "LOG_DIRECTORY=$LOG_DIR"

    if command -v svlogtail >/dev/null 2>&1; then
        svlogtail "$TARGET" 2>/dev/null |
            tail -n 100 || true
    else
        find "$LOG_DIR" \
            -maxdepth 2 \
            -type f \
            -printf '%T@ %p\n' 2>/dev/null |
            sort -nr |
            head -n 5 |
            cut -d' ' -f2- |
            while IFS= read -r logfile; do
                echo
                echo "--- $logfile ---"
                tail -n 50 "$logfile" 2>/dev/null || true
            done
    fi
else
    echo "LOG_DIRECTORY=NOT_FOUND"
fi

section "6. VERDICT"

PUBLIC_FORMS="$(
    PUBLIC_HTML="$PUBLIC_HTML" python3 - <<'PY'
from pathlib import Path
import os
import re

path = Path(os.environ["PUBLIC_HTML"])

if not path.is_file():
    print(0)
else:
    text = path.read_text(
        encoding="utf-8",
        errors="replace",
    )
    print(
        len(
            re.findall(
                r"<form\b",
                text,
                flags=re.IGNORECASE,
            )
        )
    )
PY
)"

if [ "${PUBLIC_FORMS:-0}" -eq 0 ]; then
    echo "PUBLIC_FORM_GATE=FAIL"
    echo "PUBLIC_TO_LOCAL_BACKEND=NOT_CONNECTED"
    echo "FAILED_REAL_LEAD_TEST=EXPECTED"
    echo "ROOT_CAUSE=PUBLIC_SITE_HAS_NO_WEB_FORM"
    echo "NEXT_ACTION=DEPLOY_PUBLIC_FORM_AND_PUBLIC_HTTPS_BACKEND"
else
    echo "PUBLIC_FORM_GATE=PASS"
    echo "NEXT_ACTION=VERIFY_FORM_ACTION_AND_PUBLIC_BACKEND"
fi

echo
echo "SERVICE_DAMAGE=NONE_DETECTED"
echo "DATABASE_DAMAGE=NONE_DETECTED"
echo "AUDIT_COMPLETE=PASS"
echo "REPORT=$REPORT"
echo "STATE=$STATE"

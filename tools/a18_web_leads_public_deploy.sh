#!/data/data/com.termux/files/usr/bin/bash

set -Eeuo pipefail
umask 077

PREFIX="${PREFIX:-/data/data/com.termux/files/usr}"
PROJECT="$HOME/AntiVavilon"

BACKEND_SERVICE="a18-web-leads"
BACKEND_TARGET="$PREFIX/var/service/$BACKEND_SERVICE"

TUNNEL_SERVICE="a18-web-leads-tunnel"
TUNNEL_TARGET="$PREFIX/var/service/$TUNNEL_SERVICE"
TUNNEL_NAME="a18-web-leads-public"

PUBLIC_HOST="leads.a18.systems"
PUBLIC_BACKEND="https://${PUBLIC_HOST}"
SURGE_DOMAIN="a18-systems-kz.surge.sh"
PUBLIC_SITE="https://${SURGE_DOMAIN}"

LOCAL_BACKEND="http://127.0.0.1:5000"

STAMP="$(date +%Y%m%d_%H%M%S)"

RUNTIME="$PROJECT/runtime"
DOWNLOADS="$HOME/storage/downloads"
BACKUPS="$PROJECT/backups"
CONFIG_DIR="$PROJECT/config/cloudflared"
LOG_ROOT="$PROJECT/logs/runit/$TUNNEL_SERVICE"

STATE="$RUNTIME/public_deploy_${STAMP}"
STAGE="$STATE/surge_stage"

REPORT="$DOWNLOADS/A18_WEB_LEADS_PUBLIC_DEPLOY_${STAMP}.txt"
EVIDENCE="$RUNTIME/a18_web_leads_public_release_${STAMP}.json"

ORIGINAL_PUBLIC="$STATE/original_public_index.html"
LOCAL_HTML="$STATE/local_backend_index.html"
DEPLOYED_PUBLIC="$STATE/deployed_public_index.html"
ROUTE_LOG="$STATE/cloudflare_dns_route.txt"
POST_DATA="$STATE/control_post_data.txt"
POST_RESPONSE="$STATE/control_post_response.html"
DB_LIST="$STATE/databases.txt"
DB_MATCH="$STATE/database_match.json"
TUNNEL_LIST="$STATE/tunnel_list.json"

CONTROL_MARKER="A18-PUBLIC-LEAD-${STAMP}"

mkdir -p \
    "$RUNTIME" \
    "$DOWNLOADS" \
    "$BACKUPS" \
    "$CONFIG_DIR" \
    "$LOG_ROOT" \
    "$STATE" \
    "$STAGE"

exec > >(tee "$REPORT") 2>&1

fail() {
    echo
    echo "PUBLIC_DEPLOY=FAIL"
    echo "REASON=$*"
    echo "REPORT=$REPORT"
    echo "STATE=$STATE"
    exit 1
}

section() {
    echo
    echo "============================================"
    echo " $*"
    echo "============================================"
}

extract_main_pid() {
    printf '%s\n' "$1" |
        cut -d';' -f1 |
        sed -n 's/.*(pid \([0-9][0-9]*\)).*/\1/p'
}

wait_for_service() {
    local target="$1"
    local attempts="${2:-30}"
    local counter=0
    local status=""
    local pid=""

    while [ "$counter" -lt "$attempts" ]; do
        status="$(sv status "$target" 2>&1 || true)"
        pid="$(extract_main_pid "$status")"

        if [ -n "$pid" ] &&
           kill -0 "$pid" 2>/dev/null; then
            printf '%s\n' "$status"
            return 0
        fi

        sleep 2
        counter=$((counter + 1))
    done

    printf '%s\n' "$status"
    return 1
}

section "A18 WEB LEADS — PUBLIC DEPLOYMENT"

date
echo "PROJECT=$PROJECT"
echo "PUBLIC_SITE=$PUBLIC_SITE"
echo "PUBLIC_BACKEND=$PUBLIC_BACKEND"
echo "CONTROL_MARKER=$CONTROL_MARKER"
echo "REPORT=$REPORT"

section "1. LOCAL BACKEND GATE"

[ -d "$BACKEND_TARGET" ] ||
    fail "backend service directory not found"

BACKEND_STATUS_INITIAL="$(
    sv status "$BACKEND_TARGET" 2>&1
)"

BACKEND_PID_INITIAL="$(
    extract_main_pid "$BACKEND_STATUS_INITIAL"
)"

echo "BACKEND_STATUS_INITIAL=$BACKEND_STATUS_INITIAL"
echo "BACKEND_PID_INITIAL=${BACKEND_PID_INITIAL:-NONE}"

[ -n "$BACKEND_PID_INITIAL" ] ||
    fail "backend PID not detected"

kill -0 "$BACKEND_PID_INITIAL" 2>/dev/null ||
    fail "backend process is not alive"

LOCAL_CODE="$(
    curl \
        --silent \
        --show-error \
        --connect-timeout 5 \
        --max-time 15 \
        --output "$LOCAL_HTML" \
        --write-out '%{http_code}' \
        "$LOCAL_BACKEND/"
)"

echo "LOCAL_HTTP_CODE=$LOCAL_CODE"
echo "LOCAL_HTML_BYTES=$(wc -c < "$LOCAL_HTML")"

[ "$LOCAL_CODE" = "200" ] ||
    fail "local backend root returned HTTP $LOCAL_CODE"

grep -Eqi '<form[[:space:]>]' "$LOCAL_HTML" ||
    fail "local backend HTML has no form"

grep -Eqi 'action=["'\'']/submit' "$LOCAL_HTML" ||
    fail "local form does not point to /submit"

echo "LOCAL_BACKEND_GATE=PASS"

section "2. REQUIRED COMMANDS"

if ! command -v cloudflared >/dev/null 2>&1; then
    echo "CLOUDFLARED=NOT_INSTALLED"
    echo "Installing cloudflared from Termux repository..."

    pkg install -y cloudflared ||
        fail "cloudflared installation failed"
fi

CLOUDFLARED_BIN="$(command -v cloudflared)"

echo "CLOUDFLARED_BIN=$CLOUDFLARED_BIN"
cloudflared version

if ! command -v surge >/dev/null 2>&1; then
    echo "SURGE=NOT_INSTALLED"

    if ! command -v npm >/dev/null 2>&1; then
        pkg install -y nodejs-lts ||
            fail "Node.js installation failed"
    fi

    npm install --global surge ||
        fail "Surge CLI installation failed"
fi

SURGE_BIN="$(command -v surge)"

echo "SURGE_BIN=$SURGE_BIN"
surge --version || true

section "3. CLOUDFLARE AUTHORIZATION"

CLOUDFLARED_HOME="$HOME/.cloudflared"
CERT_FILE="$CLOUDFLARED_HOME/cert.pem"

mkdir -p "$CLOUDFLARED_HOME"
chmod 700 "$CLOUDFLARED_HOME"

if [ ! -s "$CERT_FILE" ]; then
    echo "CLOUDFLARE_AUTHORIZATION=REQUIRED"
    echo
    echo "Сейчас откроется страница Cloudflare."
    echo "Выбери домен a18.systems и подтверди доступ."
    echo

    cloudflared tunnel login ||
        fail "Cloudflare authorization failed"
fi

[ -s "$CERT_FILE" ] ||
    fail "Cloudflare certificate was not created"

chmod 600 "$CERT_FILE" 2>/dev/null || true

echo "CLOUDFLARE_AUTHORIZATION=PASS"
echo "CLOUDFLARE_CERTIFICATE_PRESENT=PASS"

section "4. NAMED TUNNEL"

cloudflared tunnel list --output json > "$TUNNEL_LIST"

TUNNEL_UUID="$(
    TUNNEL_NAME="$TUNNEL_NAME" \
    TUNNEL_LIST="$TUNNEL_LIST" \
    python3 - <<'PY'
import json
import os
from pathlib import Path

name = os.environ["TUNNEL_NAME"]
path = Path(os.environ["TUNNEL_LIST"])

try:
    tunnels = json.loads(
        path.read_text(
            encoding="utf-8",
            errors="strict",
        )
    )
except Exception:
    tunnels = []

for tunnel in tunnels:
    if tunnel.get("name") == name:
        print(
            tunnel.get("id")
            or tunnel.get("uuid")
            or ""
        )
        break
PY
)"

if [ -z "$TUNNEL_UUID" ]; then
    echo "Creating named tunnel: $TUNNEL_NAME"

    cloudflared tunnel create "$TUNNEL_NAME" ||
        fail "named tunnel creation failed"

    cloudflared tunnel list --output json > "$TUNNEL_LIST"

    TUNNEL_UUID="$(
        TUNNEL_NAME="$TUNNEL_NAME" \
        TUNNEL_LIST="$TUNNEL_LIST" \
        python3 - <<'PY'
import json
import os
from pathlib import Path

name = os.environ["TUNNEL_NAME"]

tunnels = json.loads(
    Path(
        os.environ["TUNNEL_LIST"]
    ).read_text(
        encoding="utf-8",
        errors="strict",
    )
)

for tunnel in tunnels:
    if tunnel.get("name") == name:
        print(
            tunnel.get("id")
            or tunnel.get("uuid")
            or ""
        )
        break
PY
    )"
fi

[ -n "$TUNNEL_UUID" ] ||
    fail "tunnel UUID was not resolved"

CREDENTIAL_FILE="$CLOUDFLARED_HOME/${TUNNEL_UUID}.json"

[ -s "$CREDENTIAL_FILE" ] ||
    fail "tunnel credentials not found: $CREDENTIAL_FILE"

chmod 600 "$CREDENTIAL_FILE" 2>/dev/null || true

echo "TUNNEL_NAME=$TUNNEL_NAME"
echo "TUNNEL_UUID=$TUNNEL_UUID"
echo "TUNNEL_CREDENTIALS_PRESENT=PASS"

section "5. CLOUDFLARE CONFIGURATION"

CONFIG_FILE="$CONFIG_DIR/a18-web-leads.yml"

cat > "$CONFIG_FILE.tmp" <<EOF
tunnel: ${TUNNEL_UUID}
credentials-file: ${CREDENTIAL_FILE}

ingress:
  - hostname: ${PUBLIC_HOST}
    service: ${LOCAL_BACKEND}

  - service: http_status:404
EOF

mv "$CONFIG_FILE.tmp" "$CONFIG_FILE"
chmod 600 "$CONFIG_FILE"

echo "CONFIG_FILE=$CONFIG_FILE"

cloudflared \
    --config "$CONFIG_FILE" \
    tunnel ingress validate ||
    fail "Cloudflare ingress validation failed"

echo "CLOUDFLARE_INGRESS_VALID=PASS"

section "6. PUBLIC DNS ROUTE"

set +e

cloudflared tunnel route dns \
    "$TUNNEL_UUID" \
    "$PUBLIC_HOST" \
    > "$ROUTE_LOG" 2>&1

ROUTE_RC=$?

set -e

cat "$ROUTE_LOG"

if [ "$ROUTE_RC" -ne 0 ]; then
    if grep -Eqi \
        'already exists|already has|record.*exists' \
        "$ROUTE_LOG"; then
        echo "DNS_ROUTE_ALREADY_EXISTS=YES"
        echo "DNS_ROUTE_COMMAND=CONTINUING_TO_LIVE_CHECK"
    else
        fail "Cloudflare DNS route creation failed"
    fi
else
    echo "DNS_ROUTE_CREATED=PASS"
fi

section "7. RUNIT TUNNEL SERVICE"

SERVICE_ROOT="$PREFIX/var/service"
TEMP_SERVICE="$SERVICE_ROOT/.${TUNNEL_SERVICE}.install.$$"
SERVICE_BACKUP="$BACKUPS/${TUNNEL_SERVICE}_${STAMP}"

rm -rf "$TEMP_SERVICE"
mkdir -p "$TEMP_SERVICE/log"

cat > "$TEMP_SERVICE/run" <<EOF
#!${PREFIX}/bin/bash
set -Eeuo pipefail
umask 077

export HOME='${HOME}'
export PREFIX='${PREFIX}'

exec '${CLOUDFLARED_BIN}' \
    --no-autoupdate \
    --config '${CONFIG_FILE}' \
    tunnel run '${TUNNEL_UUID}'
EOF

cat > "$TEMP_SERVICE/log/run" <<EOF
#!${PREFIX}/bin/sh
set -eu
umask 077

mkdir -p '${LOG_ROOT}'

exec '${PREFIX}/bin/svlogd' \
    -tt '${LOG_ROOT}'
EOF

printf '%s\n' "YES" > "$TEMP_SERVICE/APPROVED"

chmod 700 \
    "$TEMP_SERVICE/run" \
    "$TEMP_SERVICE/log/run"

chmod 600 "$TEMP_SERVICE/APPROVED"

if [ -e "$TUNNEL_TARGET" ]; then
    sv down "$TUNNEL_TARGET" 2>/dev/null || true
    sleep 2

    mv "$TUNNEL_TARGET" "$SERVICE_BACKUP"

    echo "OLD_TUNNEL_SERVICE_BACKUP=$SERVICE_BACKUP"
fi

mv "$TEMP_SERVICE" "$TUNNEL_TARGET"

# RUNIT_SUPERVISOR_READINESS_GATE
#
# runsvdir обнаруживает новые каталоги асинхронно.
# Перед sv up ждём появления управляющего FIFO supervise/ok.

touch "$SERVICE_ROOT" 2>/dev/null || true

SUPERVISOR_READY=0
SUPERVISOR_ATTEMPT=0

while [ "$SUPERVISOR_ATTEMPT" -lt 30 ]; do
    if [ -p "$TUNNEL_TARGET/supervise/ok" ] ||
       [ -e "$TUNNEL_TARGET/supervise/ok" ]; then
        SUPERVISOR_READY=1
        break
    fi

    SUPERVISOR_ATTEMPT=$((SUPERVISOR_ATTEMPT + 1))

    echo         "WAITING_FOR_RUNIT_SUPERVISOR="         "attempt=$SUPERVISOR_ATTEMPT"

    sleep 1
done

if [ "$SUPERVISOR_READY" -ne 1 ]; then
    echo
    echo "=== RUNIT DIAGNOSTICS ==="

    ps -A -o pid,args 2>/dev/null |
        grep '[r]unsvdir' || true

    echo
    find "$TUNNEL_TARGET"         -maxdepth 3         -printf '%y %m %p\n' 2>/dev/null || true

    fail "runsvdir did not create supervise/ok for tunnel service"
fi

echo "RUNIT_SUPERVISOR_READY=PASS"

sv up "$TUNNEL_TARGET"

TUNNEL_STATUS="$(
    wait_for_service "$TUNNEL_TARGET" 30
)" || {
    echo "TUNNEL_STATUS=$TUNNEL_STATUS"

    find "$LOG_ROOT" \
        -maxdepth 1 \
        -type f \
        -exec tail -n 100 {} \; 2>/dev/null || true

    fail "tunnel runit service did not become healthy"
}

TUNNEL_PID_INITIAL="$(
    extract_main_pid "$TUNNEL_STATUS"
)"

echo "TUNNEL_STATUS=$TUNNEL_STATUS"
echo "TUNNEL_PID_INITIAL=$TUNNEL_PID_INITIAL"

[ -n "$TUNNEL_PID_INITIAL" ] ||
    fail "tunnel PID not detected"

kill -0 "$TUNNEL_PID_INITIAL" 2>/dev/null ||
    fail "tunnel process is not alive"

echo "TUNNEL_RUNIT_SERVICE=PASS"

section "8. PUBLIC BACKEND VERIFICATION"

PUBLIC_BACKEND_CODE="000"
ATTEMPT=0

while [ "$ATTEMPT" -lt 60 ]; do
    PUBLIC_BACKEND_CODE="$(
        curl \
            --silent \
            --show-error \
            --connect-timeout 10 \
            --max-time 20 \
            --output "$STATE/public_backend_root.html" \
            --write-out '%{http_code}' \
            "$PUBLIC_BACKEND/" \
            2>/dev/null || true
    )"

    case "$PUBLIC_BACKEND_CODE" in
        200|301|302|303|307|308)
            break
            ;;
    esac

    ATTEMPT=$((ATTEMPT + 1))
    echo \
        "WAITING_FOR_PUBLIC_BACKEND=" \
        "attempt=$ATTEMPT code=$PUBLIC_BACKEND_CODE"

    sleep 3
done

echo "PUBLIC_BACKEND_HTTP_CODE=$PUBLIC_BACKEND_CODE"

case "$PUBLIC_BACKEND_CODE" in
    200|301|302|303|307|308)
        ;;
    *)
        find "$LOG_ROOT" \
            -maxdepth 1 \
            -type f \
            -exec tail -n 100 {} \; 2>/dev/null || true

        fail "public backend is not reachable"
        ;;
esac

OPTIONS_HEADERS="$STATE/public_submit_options.txt"

curl \
    --silent \
    --show-error \
    --include \
    --request OPTIONS \
    --connect-timeout 10 \
    --max-time 20 \
    "$PUBLIC_BACKEND/submit" \
    > "$OPTIONS_HEADERS"

sed -n '1,30p' "$OPTIONS_HEADERS"

grep -Eqi '^HTTP/[^ ]+ (200|204)' "$OPTIONS_HEADERS" ||
    fail "public /submit OPTIONS check failed"

grep -Eqi \
    '^Allow:.*POST|^Access-Control-Allow-Methods:.*POST' \
    "$OPTIONS_HEADERS" ||
    fail "public /submit route does not declare POST"

echo "PUBLIC_BACKEND_GATE=PASS"

section "9. BUILD SAFE SURGE STAGE"

PUBLIC_CURRENT_CODE="$(
    curl \
        --location \
        --silent \
        --show-error \
        --connect-timeout 15 \
        --max-time 30 \
        --output "$ORIGINAL_PUBLIC" \
        --write-out '%{http_code}' \
        "$PUBLIC_SITE"
)"

echo "CURRENT_PUBLIC_HTTP_CODE=$PUBLIC_CURRENT_CODE"
echo "CURRENT_PUBLIC_BYTES=$(wc -c < "$ORIGINAL_PUBLIC")"

[ "$PUBLIC_CURRENT_CODE" = "200" ] ||
    fail "current Surge site could not be backed up"

ORIGINAL_PUBLIC="$ORIGINAL_PUBLIC" \
LOCAL_HTML="$LOCAL_HTML" \
OUTPUT="$STAGE/index.html" \
PUBLIC_BACKEND="$PUBLIC_BACKEND" \
python3 - <<'PY'
import os
import re
from pathlib import Path

public_path = Path(os.environ["ORIGINAL_PUBLIC"])
local_path = Path(os.environ["LOCAL_HTML"])
output_path = Path(os.environ["OUTPUT"])
backend = os.environ["PUBLIC_BACKEND"].rstrip("/")

public_html = public_path.read_text(
    encoding="utf-8",
    errors="replace",
)

local_html = local_path.read_text(
    encoding="utf-8",
    errors="replace",
)

form_match = re.search(
    r"(?is)<form\b.*?</form>",
    local_html,
)

if not form_match:
    raise SystemExit(
        "FORM_EXTRACTION=FAIL local form not found"
    )

form_html = form_match.group(0)

if re.search(
    r"(?i)\baction\s*=",
    form_html,
):
    form_html = re.sub(
        r"""(?i)\baction\s*=\s*(['"]).*?\1""",
        f'action="{backend}/submit"',
        form_html,
        count=1,
    )
else:
    form_html = re.sub(
        r"(?i)<form\b",
        (
            f'<form action="{backend}/submit"'
        ),
        form_html,
        count=1,
    )

if not re.search(
    r"(?i)\bmethod\s*=",
    form_html,
):
    form_html = re.sub(
        r"(?i)<form\b",
        '<form method="POST"',
        form_html,
        count=1,
    )

form_html = re.sub(
    r"(?i)<form\b",
    (
        '<form id="a18-public-lead-form" '
        'data-a18-public-form="1"'
    ),
    form_html,
    count=1,
)

section = f"""
<!-- A18_PUBLIC_LEAD_FORM_BEGIN -->
<section id="a18-lead-form-section"
         aria-labelledby="a18-lead-form-title">
  <style>
    #a18-lead-form-section {{
      max-width: 760px;
      margin: 42px auto;
      padding: 28px;
      border-radius: 18px;
      background: rgba(255, 255, 255, 0.96);
      color: #151515;
      box-sizing: border-box;
      box-shadow: 0 12px 35px rgba(0, 0, 0, 0.14);
    }}

    #a18-lead-form-section h2 {{
      margin: 0 0 8px;
      font-size: 28px;
      line-height: 1.2;
    }}

    #a18-lead-form-section .a18-form-note {{
      margin: 0 0 22px;
      line-height: 1.5;
      opacity: 0.78;
    }}

    #a18-lead-form-section form {{
      display: grid;
      gap: 14px;
    }}

    #a18-lead-form-section label {{
      display: grid;
      gap: 6px;
      font-weight: 600;
    }}

    #a18-lead-form-section input,
    #a18-lead-form-section textarea,
    #a18-lead-form-section select {{
      width: 100%;
      padding: 12px 14px;
      border: 1px solid #b7b7b7;
      border-radius: 10px;
      box-sizing: border-box;
      background: #ffffff;
      color: #151515;
      font: inherit;
    }}

    #a18-lead-form-section textarea {{
      min-height: 120px;
      resize: vertical;
    }}

    #a18-lead-form-section button,
    #a18-lead-form-section input[type="submit"] {{
      min-height: 48px;
      padding: 12px 18px;
      border: 0;
      border-radius: 10px;
      cursor: pointer;
      font: inherit;
      font-weight: 700;
    }}
  </style>

  <h2 id="a18-lead-form-title">
    Оставить заявку
  </h2>

  <p class="a18-form-note">
    Опишите задачу. Заявка поступит напрямую
    в рабочий контур A18.SYSTEMS.
  </p>

  {form_html}
</section>
<!-- A18_PUBLIC_LEAD_FORM_END -->
"""

public_html = re.sub(
    r"""(?is)
        <!--\s*A18_PUBLIC_LEAD_FORM_BEGIN\s*-->
        .*?
        <!--\s*A18_PUBLIC_LEAD_FORM_END\s*-->
    """,
    "",
    public_html,
    flags=re.VERBOSE,
)

if re.search(
    r"(?i)</body\s*>",
    public_html,
):
    public_html = re.sub(
        r"(?i)</body\s*>",
        section + "\n</body>",
        public_html,
        count=1,
    )
else:
    public_html += section

output_path.write_text(
    public_html,
    encoding="utf-8",
)

print("FORM_EXTRACTION=PASS")
print(f"FORM_ACTION={backend}/submit")
print(f"STAGED_INDEX={output_path}")
print(f"STAGED_BYTES={output_path.stat().st_size}")
PY

cp "$STAGE/index.html" "$STAGE/200.html"

printf '%s\n' "$SURGE_DOMAIN" > "$STAGE/CNAME"

grep -Fq \
    "action=\"$PUBLIC_BACKEND/submit\"" \
    "$STAGE/index.html" ||
    fail "staged public form action is incorrect"

grep -Fq \
    'data-a18-public-form="1"' \
    "$STAGE/index.html" ||
    fail "staged public form marker is absent"

echo "SAFE_SURGE_STAGE=PASS"
echo "SURGE_STAGE=$STAGE"

section "10. SURGE DEPLOYMENT"

echo "Deploying safe stage to $SURGE_DOMAIN"
echo "If Surge requests authorization, complete it once."

surge "$STAGE" "$SURGE_DOMAIN" ||
    fail "Surge deployment failed"

echo "SURGE_DEPLOYMENT_COMMAND=PASS"

section "11. VERIFY DEPLOYED FORM"

DEPLOYED_CODE="000"
ATTEMPT=0

while [ "$ATTEMPT" -lt 20 ]; do
    DEPLOYED_CODE="$(
        curl \
            --location \
            --silent \
            --show-error \
            --connect-timeout 10 \
            --max-time 30 \
            --output "$DEPLOYED_PUBLIC" \
            --write-out '%{http_code}' \
            "$PUBLIC_SITE" \
            2>/dev/null || true
    )"

    if [ "$DEPLOYED_CODE" = "200" ] &&
       grep -Fq \
           "action=\"$PUBLIC_BACKEND/submit\"" \
           "$DEPLOYED_PUBLIC" &&
       grep -Fq \
           'data-a18-public-form="1"' \
           "$DEPLOYED_PUBLIC"; then
        break
    fi

    ATTEMPT=$((ATTEMPT + 1))
    echo \
        "WAITING_FOR_SURGE_DEPLOYMENT=" \
        "attempt=$ATTEMPT code=$DEPLOYED_CODE"

    sleep 3
done

echo "DEPLOYED_PUBLIC_HTTP_CODE=$DEPLOYED_CODE"

[ "$DEPLOYED_CODE" = "200" ] ||
    fail "deployed Surge site did not return HTTP 200"

grep -Fq \
    "action=\"$PUBLIC_BACKEND/submit\"" \
    "$DEPLOYED_PUBLIC" ||
    fail "public form action was not deployed"

grep -Fq \
    'data-a18-public-form="1"' \
    "$DEPLOYED_PUBLIC" ||
    fail "public form marker was not deployed"

echo "PUBLIC_FORM_GATE=PASS"
echo "PUBLIC_FORM_ACTION=$PUBLIC_BACKEND/submit"

section "12. PREPARE CONTROL SUBMISSION"

LATEST_E2E_JSON="$(
    find "$RUNTIME" \
        -maxdepth 1 \
        -type f \
        -name 'a18_web_leads_e2e_*.json' \
        -printf '%T@ %p\n' 2>/dev/null |
        sort -nr |
        sed -n '1{s/^[^ ]* //;p;}'
)"

[ -n "$LATEST_E2E_JSON" ] &&
[ -s "$LATEST_E2E_JSON" ] ||
    fail "latest E2E JSON not found"

LOCAL_HTML="$LOCAL_HTML" \
E2E_JSON="$LATEST_E2E_JSON" \
MARKER="$CONTROL_MARKER" \
OUTPUT="$POST_DATA" \
python3 - <<'PY'
import json
import os
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlencode


class FormInspector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_form = False
        self.fields = []
        self.select_name = None
        self.select_value = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        tag = tag.lower()

        if tag == "form" and not self.in_form:
            self.in_form = True
            return

        if not self.in_form:
            return

        if tag == "input":
            name = attrs.get("name")

            if not name:
                return

            field_type = attrs.get(
                "type",
                "text",
            ).lower()

            if field_type in {
                "submit",
                "button",
                "reset",
                "file",
            }:
                return

            self.fields.append(
                {
                    "name": name,
                    "type": field_type,
                    "value": attrs.get("value", ""),
                    "textarea": False,
                }
            )

        elif tag == "textarea":
            name = attrs.get("name")

            if name:
                self.fields.append(
                    {
                        "name": name,
                        "type": "textarea",
                        "value": "",
                        "textarea": True,
                    }
                )

        elif tag == "select":
            self.select_name = attrs.get("name")
            self.select_value = None

        elif (
            tag == "option"
            and self.select_name
            and self.select_value is None
        ):
            self.select_value = attrs.get(
                "value",
                "",
            )

    def handle_endtag(self, tag):
        tag = tag.lower()

        if tag == "select" and self.select_name:
            self.fields.append(
                {
                    "name": self.select_name,
                    "type": "select",
                    "value": self.select_value or "",
                    "textarea": False,
                }
            )

            self.select_name = None
            self.select_value = None

        elif tag == "form" and self.in_form:
            self.in_form = False


local_html = Path(
    os.environ["LOCAL_HTML"]
).read_text(
    encoding="utf-8",
    errors="replace",
)

e2e_data = json.loads(
    Path(
        os.environ["E2E_JSON"]
    ).read_text(
        encoding="utf-8",
        errors="strict",
    )
)

marker = os.environ["MARKER"]

inspector = FormInspector()
inspector.feed(local_html)

if not inspector.fields:
    raise SystemExit(
        "POST_DATA_BUILD=FAIL no form fields"
    )

source_form = e2e_data.get("form", {})

if not isinstance(source_form, dict):
    source_form = {}

payload = {}

for field in inspector.fields:
    name = field["name"]
    lowered = name.lower()
    field_type = field["type"]

    if name in source_form:
        value = source_form[name]

        if value is None:
            value = ""

        if not isinstance(
            value,
            (str, int, float, bool),
        ):
            value = str(value)

        payload[name] = str(value)
        continue

    if field_type in {"checkbox", "radio"}:
        payload[name] = field["value"] or "on"

    elif "phone" in lowered or "tel" in lowered:
        payload[name] = "+77000000000"

    elif "email" in lowered or "mail" in lowered:
        payload[name] = "a18.control@example.com"

    elif "company" in lowered or "organization" in lowered:
        payload[name] = "A18 CONTROL"

    elif (
        "name" in lowered
        or "fio" in lowered
        or "имя" in lowered
    ):
        payload[name] = "Сергей"

    else:
        payload[name] = field["value"] or "A18 CONTROL"

target = None

for field in inspector.fields:
    if field["textarea"]:
        target = field["name"]
        break

if target is None:
    priorities = (
        "message",
        "comment",
        "request",
        "description",
        "details",
        "note",
        "text",
        "company",
        "name",
    )

    for priority in priorities:
        for field in inspector.fields:
            if priority in field["name"].lower():
                target = field["name"]
                break

        if target:
            break

if target is None:
    target = inspector.fields[0]["name"]

payload[target] = (
    f"TEST — НЕ КЛИЕНТ — {marker}"
)

Path(
    os.environ["OUTPUT"]
).write_text(
    urlencode(payload),
    encoding="utf-8",
)

print("POST_DATA_BUILD=PASS")
print(f"POST_FIELD_COUNT={len(payload)}")
print(f"MARKER_FIELD={target}")
PY

[ -s "$POST_DATA" ] ||
    fail "control POST data was not generated"

echo "CONTROL_MARKER=$CONTROL_MARKER"

section "13. PUBLIC HTTPS CONTROL POST"

POST_CODE="$(
    curl \
        --location \
        --silent \
        --show-error \
        --connect-timeout 15 \
        --max-time 45 \
        --header \
        'Content-Type: application/x-www-form-urlencoded' \
        --header \
        "Origin: $PUBLIC_SITE" \
        --header \
        "Referer: $PUBLIC_SITE/" \
        --data-binary "@$POST_DATA" \
        --output "$POST_RESPONSE" \
        --write-out '%{http_code}' \
        "$PUBLIC_BACKEND/submit"
)"

echo "PUBLIC_POST_HTTP_CODE=$POST_CODE"
echo "PUBLIC_POST_RESPONSE_BYTES=$(wc -c < "$POST_RESPONSE")"

case "$POST_CODE" in
    200|201|202|204|301|302|303|307|308)
        ;;
    *)
        sed -n '1,100p' "$POST_RESPONSE" || true
        fail "public control POST returned HTTP $POST_CODE"
        ;;
esac

echo "PUBLIC_HTTPS_SUBMISSION=PASS"

section "14. DATABASE CAPTURE"

PROJECT="$PROJECT" \
OUTPUT="$DB_LIST" \
python3 - <<'PY'
import os
from pathlib import Path

project = Path(os.environ["PROJECT"])
output = Path(os.environ["OUTPUT"])

excluded = {
    ".git",
    ".venv",
    ".venv-core",
    "node_modules",
    "backups",
    "__pycache__",
    "runtime",
}

suffixes = (
    ".db",
    ".sqlite",
    ".sqlite3",
)

databases = set()

for root, directories, files in os.walk(project):
    directories[:] = [
        name
        for name in directories
        if name not in excluded
    ]

    root_path = Path(root)

    try:
        depth = len(
            root_path.relative_to(project).parts
        )
    except ValueError:
        continue

    if depth > 5:
        directories[:] = []
        continue

    for filename in files:
        if filename.lower().endswith(suffixes):
            path = (root_path / filename).resolve()

            if path.is_file():
                databases.add(path)

output.write_text(
    "".join(
        f"{path}\n"
        for path in sorted(
            databases,
            key=str,
        )
    ),
    encoding="utf-8",
)

print(f"DATABASE_COUNT={len(databases)}")

for path in sorted(databases, key=str):
    print(f"DATABASE={path}")
PY

[ -s "$DB_LIST" ] ||
    fail "no SQLite databases discovered"

FOUND=0
ATTEMPT=0

while [ "$ATTEMPT" -lt 30 ]; do
    set +e

    MARKER="$CONTROL_MARKER" \
    DB_LIST="$DB_LIST" \
    RESULT="$DB_MATCH" \
    python3 - <<'PY'
import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

marker = os.environ["MARKER"]

database_paths = [
    Path(line.strip())
    for line in Path(
        os.environ["DB_LIST"]
    ).read_text(
        encoding="utf-8",
        errors="replace",
    ).splitlines()
    if line.strip()
]

matches = []
errors = []


def quote_identifier(value):
    return '"' + value.replace('"', '""') + '"'


for database_path in database_paths:
    try:
        connection = sqlite3.connect(
            f"file:{database_path}?mode=ro",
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
                        (
                            "PRAGMA table_info("
                            f"{quote_identifier(table)}"
                            ")"
                        )
                    )
                ]

                if not columns:
                    continue

                conditions = [
                    (
                        "CAST("
                        f"{quote_identifier(column)} "
                        "AS TEXT) LIKE ?"
                    )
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
                    f"LIMIT 10"
                )

                try:
                    cursor = connection.execute(
                        sql,
                        parameters,
                    )
                except sqlite3.OperationalError:
                    sql = (
                        f"SELECT * "
                        f"FROM {quote_identifier(table)} "
                        f"WHERE {' OR '.join(conditions)} "
                        f"LIMIT 10"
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

                        if marker in str(value):
                            marker_columns.append(column)

                    matches.append(
                        {
                            "database": str(database_path),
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
                        "database": str(database_path),
                        "table": table,
                        "error": str(exc),
                    }
                )

        connection.close()

    except Exception as exc:
        errors.append(
            {
                "database": str(database_path),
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

Path(
    os.environ["RESULT"]
).write_text(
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

    SCAN_RC=$?

    set -e

    if [ "$SCAN_RC" -eq 0 ]; then
        FOUND=1
        break
    fi

    ATTEMPT=$((ATTEMPT + 1))

    echo \
        "WAITING_FOR_DATABASE_CAPTURE=" \
        "attempt=$ATTEMPT"

    sleep 2
done

if [ "$FOUND" -ne 1 ]; then
    cat "$DB_MATCH" 2>/dev/null || true
    fail "public control lead was not found in SQLite"
fi

cat "$DB_MATCH"

echo "DATABASE_CAPTURE=PASS"

section "15. FINAL STABILITY"

BACKEND_STATUS_FINAL="$(
    sv status "$BACKEND_TARGET" 2>&1
)"

BACKEND_PID_FINAL="$(
    extract_main_pid "$BACKEND_STATUS_FINAL"
)"

TUNNEL_STATUS_FINAL="$(
    sv status "$TUNNEL_TARGET" 2>&1
)"

TUNNEL_PID_FINAL="$(
    extract_main_pid "$TUNNEL_STATUS_FINAL"
)"

echo "BACKEND_STATUS_FINAL=$BACKEND_STATUS_FINAL"
echo "BACKEND_PID_FINAL=${BACKEND_PID_FINAL:-NONE}"

echo "TUNNEL_STATUS_FINAL=$TUNNEL_STATUS_FINAL"
echo "TUNNEL_PID_FINAL=${TUNNEL_PID_FINAL:-NONE}"

[ "$BACKEND_PID_INITIAL" = "$BACKEND_PID_FINAL" ] ||
    fail \
        "backend restarted: " \
        "$BACKEND_PID_INITIAL -> $BACKEND_PID_FINAL"

[ "$TUNNEL_PID_INITIAL" = "$TUNNEL_PID_FINAL" ] ||
    fail \
        "tunnel restarted: " \
        "$TUNNEL_PID_INITIAL -> $TUNNEL_PID_FINAL"

kill -0 "$BACKEND_PID_FINAL" 2>/dev/null ||
    fail "backend process is no longer alive"

kill -0 "$TUNNEL_PID_FINAL" 2>/dev/null ||
    fail "tunnel process is no longer alive"

echo "BACKEND_STABILITY=PASS"
echo "TUNNEL_STABILITY=PASS"

section "16. RELEASE EVIDENCE"

MARKER="$CONTROL_MARKER" \
PUBLIC_SITE="$PUBLIC_SITE" \
PUBLIC_BACKEND="$PUBLIC_BACKEND" \
BACKEND_PID="$BACKEND_PID_FINAL" \
TUNNEL_PID="$TUNNEL_PID_FINAL" \
TUNNEL_UUID="$TUNNEL_UUID" \
DB_MATCH="$DB_MATCH" \
DEPLOYED_PUBLIC="$DEPLOYED_PUBLIC" \
POST_RESPONSE="$POST_RESPONSE" \
REPORT="$REPORT" \
EVIDENCE="$EVIDENCE" \
python3 - <<'PY'
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path


def sha256(path):
    digest = hashlib.sha256()

    with path.open("rb") as stream:
        for block in iter(
            lambda: stream.read(1024 * 1024),
            b"",
        ):
            digest.update(block)

    return digest.hexdigest()


files = {
    "database_match": Path(os.environ["DB_MATCH"]),
    "deployed_public_html": Path(
        os.environ["DEPLOYED_PUBLIC"]
    ),
    "public_post_response": Path(
        os.environ["POST_RESPONSE"]
    ),
    "deployment_report": Path(
        os.environ["REPORT"]
    ),
}

database_match = json.loads(
    files["database_match"].read_text(
        encoding="utf-8",
        errors="strict",
    )
)

if not database_match.get("found"):
    raise SystemExit(
        "PUBLIC_EVIDENCE=FAIL database marker absent"
    )

payload = {
    "service": "a18-web-leads",
    "decision": "PUBLIC_PRODUCTION_PATH_ACCEPTED",
    "public_deployment": "PASS",
    "production_path": "VERIFIED",
    "marker": os.environ["MARKER"],
    "public_site": os.environ["PUBLIC_SITE"],
    "public_backend": os.environ["PUBLIC_BACKEND"],
    "backend_pid": int(os.environ["BACKEND_PID"]),
    "tunnel_pid": int(os.environ["TUNNEL_PID"]),
    "tunnel_uuid": os.environ["TUNNEL_UUID"],
    "accepted_at_utc": datetime.now(
        timezone.utc
    ).isoformat(),
    "database_matches": database_match["matches"],
    "evidence": {
        name: {
            "path": str(path),
            "bytes": path.stat().st_size,
            "sha256": sha256(path),
        }
        for name, path in files.items()
        if path.is_file()
    },
}

evidence = Path(os.environ["EVIDENCE"])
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

print("PUBLIC_RELEASE_EVIDENCE_VALID=PASS")
print(f"PUBLIC_RELEASE_EVIDENCE={evidence}")
PY

[ -s "$EVIDENCE" ] ||
    fail "public release evidence was not created"

section "PUBLIC DEPLOYMENT RESULT"

echo "CONTROL_MARKER=$CONTROL_MARKER"
echo "LOCAL_BACKEND_GATE=PASS"
echo "CLOUDFLARE_AUTHORIZATION=PASS"
echo "NAMED_TUNNEL=PASS"
echo "DNS_ROUTE=PASS"
echo "TUNNEL_RUNIT_SERVICE=PASS"
echo "PUBLIC_BACKEND_GATE=PASS"
echo "SURGE_DEPLOYMENT=PASS"
echo "PUBLIC_FORM_GATE=PASS"
echo "PUBLIC_HTTPS_SUBMISSION=PASS"
echo "DATABASE_CAPTURE=PASS"
echo "BACKEND_STABILITY=PASS"
echo "TUNNEL_STABILITY=PASS"
echo "PUBLIC_RELEASE_EVIDENCE_VALID=PASS"
echo "PUBLIC_DEPLOYMENT=PASS"
echo "PRODUCTION_PATH=VERIFIED"
echo "PUBLIC_SITE=$PUBLIC_SITE"
echo "PUBLIC_BACKEND=$PUBLIC_BACKEND"
echo "REPORT=$REPORT"
echo "EVIDENCE=$EVIDENCE"

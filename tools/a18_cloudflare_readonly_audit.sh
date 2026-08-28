#!/data/data/com.termux/files/usr/bin/bash

set -Eeuo pipefail
umask 077
set +x

PREFIX="${PREFIX:-/data/data/com.termux/files/usr}"
PROJECT="$HOME/AntiVavilon"
STAMP="$(date +%Y%m%d_%H%M%S)"

DOWNLOADS="$HOME/storage/downloads"
RAW="$PROJECT/runtime/cloudflare_audit_$STAMP"
REPORT="$DOWNLOADS/A18_CLOUDFLARE_READONLY_AUDIT_$STAMP.txt"

API="https://api.cloudflare.com/client/v4"

TARGET_ZONES=(
    "a18.systems"
    "growthosquest.com"
    "growthsystemquest.com"
)

TARGET_WORKERS=(
    "a18-systems"
    "super-lake-3e3d"
)

fail() {
    echo "STOP: $*" >&2
    exit 1
}

for required in curl jq; do
    command -v "$required" >/dev/null 2>&1 ||
        fail "не найдена команда: $required"
done

mkdir -p "$RAW" "$DOWNLOADS"

if [ -n "${CLOUDFLARE_API_TOKEN:-}" ]; then
    CF_TOKEN="$CLOUDFLARE_API_TOKEN"
else
    printf 'Вставь Cloudflare API Token с правами только Read: ' >&2
    IFS= read -r -s CF_TOKEN
    printf '\n' >&2
fi

[ -n "$CF_TOKEN" ] ||
    fail "API Token не введён"

cleanup() {
    unset CF_TOKEN CLOUDFLARE_API_TOKEN
}

trap cleanup EXIT INT TERM

exec > >(tee "$REPORT") 2>&1

api_get() {
    local label="$1"
    local path="$2"
    local outfile="$3"

    local http_code
    local curl_rc=0

    http_code="$(
        curl \
            --silent \
            --show-error \
            --connect-timeout 15 \
            --max-time 60 \
            --output "$outfile" \
            --write-out '%{http_code}' \
            -H "Authorization: Bearer $CF_TOKEN" \
            -H "Accept: application/json" \
            "$API$path"
    )" || curl_rc=$?

    if [ "$curl_rc" -ne 0 ]; then
        echo "API_FAIL label=$label curl_exit=$curl_rc"
        return 1
    fi

    if ! [[ "$http_code" =~ ^2[0-9][0-9]$ ]]; then
        echo "API_FAIL label=$label http=$http_code"

        jq -r '
            .errors[]? |
            "  ERROR code=\(.code // "unknown") message=\(.message // "unknown")"
        ' "$outfile" 2>/dev/null || true

        return 1
    fi

    if ! jq -e '.success == true' "$outfile" >/dev/null 2>&1; then
        echo "API_FAIL label=$label http=$http_code success=false"

        jq -r '
            .errors[]? |
            "  ERROR code=\(.code // "unknown") message=\(.message // "unknown")"
        ' "$outfile" 2>/dev/null || true

        return 1
    fi

    echo "API_OK label=$label http=$http_code"
    return 0
}

safe_name() {
    printf '%s' "$1" |
        tr '/: ?&=*' '_' |
        tr -cd 'A-Za-z0-9._-'
}

print_dns() {
    local file="$1"

    jq -r '
        .result
        | sort_by(.name, .type)
        | .[]
        | [
            (.type // ""),
            (.name // ""),
            ((.content // "") | tostring | gsub("[\t\r\n]"; " ")),
            ((.proxied // false) | tostring),
            ((.ttl // "") | tostring)
          ]
        | @tsv
    ' "$file" |
    while IFS=$'\t' read -r type name content proxied ttl; do
        printf 'DNS type=%-6s name=%-35s proxied=%-5s ttl=%-6s content=%s\n' \
            "$type" "$name" "$proxied" "$ttl" "$content"
    done
}

print_routes() {
    local file="$1"

    local count
    count="$(jq -r '.result | length' "$file")"

    if [ "$count" -eq 0 ]; then
        echo "ROUTES=NONE"
        return
    fi

    jq -r '
        .result[]
        | [
            (.pattern // ""),
            (.script // "BYPASS"),
            (.id // "")
          ]
        | @tsv
    ' "$file" |
    while IFS=$'\t' read -r pattern script id; do
        echo "ROUTE pattern=$pattern worker=$script id=$id"
    done
}

print_workers() {
    local file="$1"

    local count
    count="$(jq -r '.result | length' "$file")"

    echo "WORKERS_COUNT=$count"

    jq -r '
        .result
        | sort_by(.id)
        | .[]
        | [
            (.id // ""),
            (.created_on // ""),
            (.modified_on // ""),
            (.compatibility_date // ""),
            ((.observability.enabled // false) | tostring)
          ]
        | @tsv
    ' "$file" |
    while IFS=$'\t' read -r id created modified compatibility observability; do
        echo "WORKER name=$id created=$created modified=$modified compatibility=$compatibility observability=$observability"
    done
}

print_domains() {
    local file="$1"

    local count
    count="$(jq -r '.result | length' "$file")"

    echo "WORKER_CUSTOM_DOMAINS_COUNT=$count"

    if [ "$count" -eq 0 ]; then
        echo "WORKER_CUSTOM_DOMAINS=NONE"
        return
    fi

    jq -r '
        .result
        | sort_by(.hostname)
        | .[]
        | [
            (.hostname // ""),
            (.service // ""),
            (.environment // "production"),
            (.zone_name // ""),
            (.id // "")
          ]
        | @tsv
    ' "$file" |
    while IFS=$'\t' read -r hostname service environment zone_name id; do
        echo "WORKER_DOMAIN hostname=$hostname worker=$service environment=$environment zone=$zone_name id=$id"
    done
}

print_deployments() {
    local worker="$1"
    local file="$2"

    local count
    count="$(jq -r '.result | length' "$file")"

    echo "DEPLOYMENTS worker=$worker count=$count"

    jq -r '
        .result[]
        | [
            (.id // ""),
            (.created_on // ""),
            (.source // ""),
            (.author_email // ""),
            (.annotations["workers/message"] // "")
          ]
        | @tsv
    ' "$file" |
    while IFS=$'\t' read -r id created source author message; do
        echo "DEPLOYMENT worker=$worker id=$id created=$created source=$source author=$author message=$message"
    done
}

declare -A ZONE_IDS=()
declare -A ZONE_ACCOUNT_IDS=()
declare -A ACCOUNT_NAMES=()

echo "============================================================"
echo " A18 CLOUDFLARE — READ-ONLY RECONNAISSANCE"
echo "============================================================"
echo "TIME=$(date --iso-8601=seconds 2>/dev/null || date)"
echo "MODE=READ_ONLY"
echo "CONFIGURATION_CHANGES=DISABLED"
echo "RAW_DIR=$RAW"
echo "REPORT=$REPORT"
echo

echo "=== 1. ZONES, DNS AND WORKER ROUTES ==="

for zone in "${TARGET_ZONES[@]}"; do
    zone_safe="$(safe_name "$zone")"
    zone_file="$RAW/zone_${zone_safe}.json"

    echo
    echo "------------------------------------------------------------"
    echo "ZONE_QUERY=$zone"

    if ! api_get \
        "zone:$zone" \
        "/zones?name=$zone&match=all&per_page=50" \
        "$zone_file"
    then
        echo "ZONE_STATUS=API_ERROR"
        continue
    fi

    zone_count="$(jq -r '.result | length' "$zone_file")"

    if [ "$zone_count" -eq 0 ]; then
        echo "ZONE_FOUND=NO"
        continue
    fi

    zone_id="$(jq -r '.result[0].id // empty' "$zone_file")"
    account_id="$(jq -r '.result[0].account.id // empty' "$zone_file")"
    account_name="$(jq -r '.result[0].account.name // empty' "$zone_file")"
    zone_status="$(jq -r '.result[0].status // "unknown"' "$zone_file")"
    zone_type="$(jq -r '.result[0].type // "unknown"' "$zone_file")"
    paused="$(jq -r '.result[0].paused // false' "$zone_file")"

    ZONE_IDS["$zone"]="$zone_id"
    ZONE_ACCOUNT_IDS["$zone"]="$account_id"

    if [ -n "$account_id" ]; then
        ACCOUNT_NAMES["$account_id"]="$account_name"
    fi

    echo "ZONE_FOUND=YES"
    echo "ZONE_NAME=$zone"
    echo "ZONE_ID=$zone_id"
    echo "ZONE_STATUS=$zone_status"
    echo "ZONE_TYPE=$zone_type"
    echo "ZONE_PAUSED=$paused"
    echo "ACCOUNT_ID=$account_id"
    echo "ACCOUNT_NAME=$account_name"

    echo -n "NAMESERVERS="
    jq -r '.result[0].name_servers[]?' "$zone_file" |
        paste -sd ',' -
    echo

    dns_file="$RAW/zone_${zone_safe}_dns.json"

    echo
    echo "--- DNS RECORDS: $zone ---"

    if api_get \
        "dns:$zone" \
        "/zones/$zone_id/dns_records?per_page=5000" \
        "$dns_file"
    then
        echo "DNS_RECORDS_COUNT=$(jq -r '.result | length' "$dns_file")"
        print_dns "$dns_file"
    else
        echo "DNS_STATUS=UNAVAILABLE"
    fi

    routes_file="$RAW/zone_${zone_safe}_routes.json"

    echo
    echo "--- WORKER ROUTES: $zone ---"

    if api_get \
        "routes:$zone" \
        "/zones/$zone_id/workers/routes" \
        "$routes_file"
    then
        echo "ROUTES_COUNT=$(jq -r '.result | length' "$routes_file")"
        print_routes "$routes_file"
    else
        echo "ROUTES_STATUS=UNAVAILABLE"
    fi
done

echo
echo "=== 2. ACCOUNT WORKERS AND CUSTOM DOMAINS ==="

shopt -s nullglob

for account_id in "${!ACCOUNT_NAMES[@]}"; do
    account_safe="$(safe_name "$account_id")"
    workers_file="$RAW/account_${account_safe}_workers.json"
    domains_file="$RAW/account_${account_safe}_worker_domains.json"

    echo
    echo "------------------------------------------------------------"
    echo "ACCOUNT_ID=$account_id"
    echo "ACCOUNT_NAME=${ACCOUNT_NAMES[$account_id]}"

    echo
    echo "--- WORKER SCRIPTS ---"

    if api_get \
        "workers:$account_id" \
        "/accounts/$account_id/workers/scripts" \
        "$workers_file"
    then
        print_workers "$workers_file"
    else
        echo "WORKERS_STATUS=UNAVAILABLE"
    fi

    echo
    echo "--- WORKER CUSTOM DOMAINS ---"

    if api_get \
        "worker-domains:$account_id" \
        "/accounts/$account_id/workers/domains" \
        "$domains_file"
    then
        print_domains "$domains_file"
    else
        echo "WORKER_CUSTOM_DOMAINS_STATUS=UNAVAILABLE"
    fi

    if [ -f "$workers_file" ] &&
       jq -e '.success == true' "$workers_file" >/dev/null 2>&1
    then
        for worker in "${TARGET_WORKERS[@]}"; do
            if jq -e --arg worker "$worker" \
                '.result[]? | select(.id == $worker)' \
                "$workers_file" >/dev/null
            then
                deployment_file="$RAW/account_${account_safe}_worker_$(safe_name "$worker")_deployments.json"

                echo
                echo "--- DEPLOYMENTS: $worker ---"

                if api_get \
                    "deployments:$worker" \
                    "/accounts/$account_id/workers/scripts/$worker/deployments" \
                    "$deployment_file"
                then
                    print_deployments "$worker" "$deployment_file"
                else
                    echo "DEPLOYMENTS_STATUS=UNAVAILABLE worker=$worker"
                fi
            fi
        done
    fi
done

worker_exists() {
    local worker="$1"
    local file

    for file in "$RAW"/account_*_workers.json; do
        if jq -e --arg worker "$worker" \
            '.success == true and any(.result[]?; .id == $worker)' \
            "$file" >/dev/null 2>&1
        then
            return 0
        fi
    done

    return 1
}

worker_has_binding() {
    local worker="$1"
    local file

    for file in "$RAW"/zone_*_routes.json; do
        if jq -e --arg worker "$worker" \
            '.success == true and any(.result[]?; .script == $worker)' \
            "$file" >/dev/null 2>&1
        then
            return 0
        fi
    done

    for file in "$RAW"/account_*_worker_domains.json; do
        if jq -e --arg worker "$worker" \
            '.success == true and any(.result[]?; .service == $worker)' \
            "$file" >/dev/null 2>&1
        then
            return 0
        fi
    done

    return 1
}

dns_name_exists() {
    local fqdn="$1"
    local file

    for file in "$RAW"/zone_*_dns.json; do
        if jq -e --arg fqdn "$fqdn" \
            '.success == true and any(.result[]?; .name == $fqdn)' \
            "$file" >/dev/null 2>&1
        then
            return 0
        fi
    done

    return 1
}

echo
echo "============================================================"
echo " AUTOMATIC SUMMARY"
echo "============================================================"

if [ -n "${ZONE_IDS["a18.systems"]:-}" ]; then
    echo "A18_ZONE_FOUND=PASS"
else
    echo "A18_ZONE_FOUND=FAIL"
fi

if worker_exists "a18-systems"; then
    echo "A18_WORKER_FOUND=PASS"
else
    echo "A18_WORKER_FOUND=FAIL"
fi

if worker_has_binding "a18-systems"; then
    echo "A18_WORKER_HAS_ROUTE_OR_DOMAIN=PASS"
else
    echo "A18_WORKER_HAS_ROUTE_OR_DOMAIN=FAIL"
fi

if dns_name_exists "a18.systems"; then
    echo "A18_APEX_DNS_FOUND=PASS"
else
    echo "A18_APEX_DNS_FOUND=FAIL"
fi

if dns_name_exists "leads.a18.systems"; then
    echo "A18_LEADS_DNS_FOUND=PASS"
else
    echo "A18_LEADS_DNS_FOUND=FAIL"
fi

if worker_exists "super-lake-3e3d"; then
    echo "SUPER_LAKE_WORKER_FOUND=YES"

    if worker_has_binding "super-lake-3e3d"; then
        echo "SUPER_LAKE_HAS_ROUTE_OR_DOMAIN=YES"
    else
        echo "SUPER_LAKE_HAS_ROUTE_OR_DOMAIN=NO"
    fi
else
    echo "SUPER_LAKE_WORKER_FOUND=NO"
    echo "SUPER_LAKE_HAS_ROUTE_OR_DOMAIN=NO"
fi

echo "AUDIT_MODE=READ_ONLY"
echo "CONFIGURATION_CHANGED=NO"
echo "TOKEN_SAVED=NO"
echo "A18_CLOUDFLARE_RECON_COMPLETE=YES"
echo
echo "REPORT=$REPORT"
echo "RAW_DIR=$RAW"

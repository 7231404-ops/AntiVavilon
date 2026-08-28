#!/data/data/com.termux/files/usr/bin/bash
set -u

cd /data/data/com.termux/files/home/AntiVavilon || exit 1

NOW="$(date -Iseconds)"
NS="$(dig +short NS a18.systems @1.1.1.1 | tr '\n' ',' | sed 's/,$//')"
CNAME="$(dig +short CNAME leads.a18.systems @1.1.1.1 | tr '\n' ',' | sed 's/,$//')"
A="$(dig +short A leads.a18.systems @1.1.1.1 | tr '\n' ',' | sed 's/,$//')"
HTTP="$(curl -L -sS --max-time 12 -o /dev/null -w '%{http_code}' \
  https://leads.a18.systems/ 2>/dev/null || true)"

STATUS="PENDING"
case "$HTTP" in
  2??|3??)
    [ -z "$CNAME" ] && STATUS="ACTIVE"
    ;;
esac

echo "$NOW STATUS=$STATUS HTTP=$HTTP NS=$NS CNAME=$CNAME A=$A"

if [ "$STATUS" = "ACTIVE" ]; then
  echo "$NOW LEADS_PROXY_ACTIVE=PASS" \
    > runtime/dns_monitor/ACTIVE.ok
fi

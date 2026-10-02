#!/data/data/com.termux/files/usr/bin/sh
echo "=== A18 PULSE $(date '+%Y-%m-%d %H:%M:%S') ==="
echo -n "Postgres SQL: "
psql -U $(whoami) -d postgres -t -A -c "SELECT 'OK (pid=' || pg_backend_pid() || ')'" 2>/dev/null || echo "FAIL"

echo "=== FUNCTIONAL HTTP ==="
printf "8080 webapp:    "
curl -s -o /dev/null -w "%{http_code}\n" --max-time 2 http://127.0.0.1:8080/

printf "8081 auth:      "
curl -s -o /dev/null -w "%{http_code}\n" --max-time 2 http://127.0.0.1:8081/

printf "1517 utopia:    "
curl -s -o /dev/null -w "%{http_code}\n" --max-time 2 http://127.0.0.1:1517/

printf "9005 gateway:   "
curl -s -o /dev/null -w "%{http_code}\n" --max-time 2 http://127.0.0.1:9005/status

echo "=== RUNIT CORE STATUS ==="
sv status "$PREFIX/var/service/cloudflared" \
          "$PREFIX/var/service/crond" \
          "$PREFIX/var/service/mesh-watchdog-9999" \
          "$PREFIX/var/service/sheriff-watchdog" \
          "$PREFIX/var/service/radio_engine"

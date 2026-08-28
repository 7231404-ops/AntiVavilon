#!/usr/bin/env bash
set -e

cd ~/AntiVavilon || exit 1

BASE="modules/radio102/health"
REPORT="$BASE/RADIO102_HEALTH_BASELINE.txt"

mkdir -p "$BASE"

echo "===== A18 RADIO102 BASELINE =====" | tee "$REPORT"
echo "Timestamp: $(date '+%Y-%m-%d %H:%M:%S %Z')" | tee -a "$REPORT"
echo | tee -a "$REPORT"

echo "===== SERVICE STATUS =====" | tee -a "$REPORT"
sv status a18-radio102-icecast | tee -a "$REPORT"
sv status a18-radio102-relay | tee -a "$REPORT"

echo | tee -a "$REPORT"
echo "===== PROCESSES =====" | tee -a "$REPORT"
pgrep -af 'icecast|ffmpeg.*127.0.0.1:8000/live' | tee -a "$REPORT" || true

echo | tee -a "$REPORT"
echo "===== ICECAST STATUS =====" | tee -a "$REPORT"
curl -sS --max-time 3 \
  http://127.0.0.1:8000/status-json.xsl | tee -a "$REPORT"

echo | tee -a "$REPORT"
echo "===== HEALTH CHECK =====" | tee -a "$REPORT"
modules/radio102/health/radio102_health.sh | tee -a "$REPORT"
HEALTH_RC=${PIPESTATUS[0]}

echo | tee -a "$REPORT"
echo "===== CONFIG HASH =====" | tee -a "$REPORT"
sha256sum \
  modules/radio102/config/icecast.xml \
  modules/radio102/health/radio102_health.sh \
  | tee -a "$REPORT"

echo | tee -a "$REPORT"
echo "===== SERVICE RUN HASH =====" | tee -a "$REPORT"
sha256sum \
  "$PREFIX/var/service/a18-radio102-icecast/run" \
  "$PREFIX/var/service/a18-radio102-relay/run" \
  | tee -a "$REPORT"

echo | tee -a "$REPORT"
echo "===== GIT STATE =====" | tee -a "$REPORT"
git status --short | tee -a "$REPORT"

echo | tee -a "$REPORT"
echo "===== BASELINE RESULT =====" | tee -a "$REPORT"

if [ "$HEALTH_RC" -eq 0 ]; then
    echo "A18 RADIO102 BASELINE: PASS" | tee -a "$REPORT"
else
    echo "A18 RADIO102 BASELINE: FAIL" | tee -a "$REPORT"
fi

echo "Health exit code: $HEALTH_RC" | tee -a "$REPORT"
echo "Report: $REPORT"

exit "$HEALTH_RC"

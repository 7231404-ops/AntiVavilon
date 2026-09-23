#!/data/data/com.termux/files/usr/bin/bash
set -e
BASE=~/AntiVavilon/A18_MESH_EVIDENCE_PACK_v1.0
mkdir -p $BASE/{00_MANIFEST,01_TECH_DATASHEET,02_TESTS/AT-{001..014},03_LOGS,04_MEASUREMENTS,05_PHOTOS,06_AUDIT}

cat > $BASE/00_MANIFEST/MANIFEST.json <<'JSON'
{
  "pack_name": "A18_MESH_EVIDENCE_PACK_v1.0",
  "version": "1.1",
  "date": "2026-05-13",
  "baseline": "A18 Mesh v1.1 Engineering Baseline",
  "installation_class": "Stationary trackside indoor, NOT rolling stock",
  "trl": "TRL 5 - utopia.a18.systems 24/7",
  "author": "Давыдов С.П."
}
JSON

cat > $BASE/00_MANIFEST/ACCEPTANCE_REPORT.md <<'MD'
# Acceptance Report - A18 Mesh v1.1
Pilot: Железорудная
Criteria: AT-001..014 PASS, Audio Uptime >=99%, Rollback <1мин
MD

for i in 001 002 003 004 005 006 007 008 009 010 011 012 013 014; do
echo "{\"at_code\":\"AT-$i\",\"status\":\"TODO\"}" > $BASE/02_TESTS/AT-$i/test.json
echo "# AT-$i RESULT - TODO" > $BASE/02_TESTS/AT-$i/RESULT.md
done

cat > $BASE/02_TESTS/AT-005/test.json <<'JSON'
{
  "at_code": "AT-005_NETWORK_LOSS",
  "name": "Network Loss 0+0=1",
  "desc": "WAN off -> playback <2s gap -> EVENT_NET_LOSS -> sync OK",
  "pass_criteria": "Gap <2s, log EVENT_NET_LOSS, no duplicates",
  "status": "TODO"
}
JSON

echo "OK $BASE"
ls -R $BASE

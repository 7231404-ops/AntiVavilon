# TCH-20 OPERATIONAL FREEZE — POST-INCIDENT VERIFIED

Обновлено: 2026-10-04 20:51:33 (UTC+5)
Коммит: faa1f21
DB SHA256: 1e25a27e3c14ad9292b5aff3fdcd5f0040ad729fcca94201e3947efae7a36cac

╔══════════════════════════════════════════════════════╗
║ TCH-20 OPERATIONAL FREEZE — POST-INCIDENT VERIFIED   ║
║                                                      ║
║ STATE:            GREEN                              ║
║ REBOOT GATE:      NOT TESTED (honest)                ║
║ SERVICES:         12/12 RUN (runsv)                  ║
║ ORPHANS:          NONE                               ║
║ HTTP ENDPOINTS:   7 × 200                            ║
║ SQLITE INTEGRITY: OK                                 ║
║ DB SHA256:        unchanged since previous freeze    ║
║                                                      ║
║ DO NOT MODIFY CORE                                   ║
╚══════════════════════════════════════════════════════╝

## CORE (runsv ownership)
runsvdir                 UP
a18-web-8080             RUN
cloudflared              RUN
crond                    RUN
dashboard                RUN   (:8091)
dashboard-3000           RUN   (:3000)
lysenko-8002             RUN   (:8002) — stable, no restart loop
mesh-watchdog-9999       RUN
radio_engine             RUN
sheriff-watchdog         RUN
tubeteika-8088           RUN   (:8088)
utopia-1517              RUN   (:1517)
verify-server            RUN   (:8090)

## HTTP
8080                     200
8088                     200
8090                     404 (normal for /; /verify → 200)
8091                     200
8002                     200
1517                     200
3000                     200

## DATA
SQLite integrity         OK
DB SHA256                1e25a27e3c14ad9292b5aff3fdcd5f0040ad729fcca94201e3947efae7a36cac

## INCIDENTS RESOLVED (2026-10-04)
Watchdog duplication     RESOLVED
  · sheriff_watchdog.sh + supervisor.sh spawned nohup copies of
    crond, tubeteika_web_radio, cloudflared — racing with runsv
  · Result: orphan PIDs with PPID=1, bind failures, restart loops
  · Fix: commit 4bac93d — those services now owned by runsv only
  · Backups: scripts/*.bak_20261004

Lysenko-8002 loop        RESOLVED
  · Orphan supervisor cycle closed
  · Stable at PID 24473 → continuous uptime

Cron treasury mismatch   RESOLVED
  · cron_treasury.sh pointed at treasury_report.py (orders only)
  · Fix: commit 7b172d3 — now uses treasury_v2.py (UNION P&L)

## COMMITS SINCE PREVIOUS FREEZE
faa1f21  (current)
4bac93d  fix(watchdog): remove process duplication with runsv
7b172d3  fix(cron): treasury_cron uses UNION P&L (treasury_v2.py)
30e5023  freeze(tch20): pre-reboot verified — operational freeze
1e129a3  feat(tch20): add web_hud HUD-player with 3 visualization modes


## EVIDENCE GATES (verified $(date '+%Y-%m-%d %H:%M'))

### Financial reconciliation
ORDERS VERIFIED                 288 000 KZT   16 records
COMMERCIAL_ARTIFACTS VERIFIED   170 166 KZT   19 records
─────────────────────────────────────────────────────
GROSS UNION                     458 166 KZT   35 records

### Gate results
CSV ↔ DB RECONCILIATION         PASS  (1:1, 16/16 records match)
UNION DUPLICATION CHECK         PASS  (0 strict tri-match, 0 ID overlap)
UNION DUPLICATION NOTE          Client name overlap: 1 ('сергей')
                                — not a duplicate (dates/amounts differ)

### Sources
CSV (orders only)               logs/treasury_202610.csv
CSV (full union)                logs/treasury_full_202610.csv
DB                              antivavilon.db (integrity_check = ok)

### Block history
Earlier attempt at CSV ↔ DB failed with /tmp permission denied.
That was VERIFICATION BLOCKED (tooling), not DATA MISMATCH.
Re-run through Python file-free diff — PASS.


## BACKUP GATE (verified 2026-10-04 21:01)

File:            backups/snapshot_20261004_210013.tar.gz
Compressed:      147 099 bytes (144 KB)
Uncompressed:    1 945 467 bytes (1.9 MB)
SHA256:          c08f330daa9773aeda6594cca22d3ec34c9f912974ac48aee28f2afd1c327682
Verification:    sha256sum -c PASS

Contents:
  · antivavilon.db (1.8 MB, atomic .backup)
  · orders.db (24 KB)
  · runsv-services/ (12 services, run + log/run)
  · termux-boot/ (3 boot scripts)
  · crontab.txt (28 lines)
  · .control_channel.env
  · scripts/ (8 key scripts)
  · MANIFEST.sha256 (38 files) + .asc

Restore:
  mkdir -p /tmp/restore && cd /tmp/restore
  tar xzf <snapshot>
  # antivavilon.db → ~/AntiVavilon/antivavilon.db
  # runsv-services/* → $PREFIX/var/service/
  # termux-boot/* → ~/.termux/boot/
  # crontab.txt → crontab < crontab.txt

NOT included (by design):
  · supervise/ directories (runtime)
  · svlogd logs (runtime)
  · ~100 untracked work files
  · unrelated *.db files in project root

## PENDING
Physical reboot/recovery test
  → обычная перезагрузка Android
  → после загрузки: ~/AntiVavilon/bin/tch20-status
  → не восстанавливать вручную

## ПРАВИЛА
Запрещено: менять verify_server.py / dashboard.py / treasury_v2.py,
           схему antivavilon.db, добавлять сервисы в runsv,
           править watchdog-скрипты —
           без конкретной управленческой задачи.
Разрешено: добавлять данные через штатный пайплайн,
           читать (tch20-status, SQLite, дашборд),
           резервировать (snapshot).

## СНЯТИЕ FREEZE
Только при появлении измеримой задачи:
  «Нужно X, потому что Y, ожидаемая выгода Z».

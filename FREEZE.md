# TCH-20 OPERATIONAL FREEZE — PRE-REBOOT VERIFIED

Дата: 2026-10-04 20:30:49 (UTC+5)
Коммит: 1e129a3
DB SHA256: 1e25a27e3c14ad9292b5aff3fdcd5f0040ad729fcca94201e3947efae7a36cac

╔══════════════════════════════════════════════════════╗
║ TCH-20 OPERATIONAL FREEZE — PRE-REBOOT VERIFIED      ║
║                                                      ║
║ STATE:            GREEN                              ║
║ REBOOT GATE:      NOT TESTED (honest)                ║
║ SERVICES:         12/12 RUN                          ║
║ HTTP ENDPOINTS:   6 × 200                            ║
║ SQLITE INTEGRITY: OK                                 ║
║ BACKUP:           MATCH                              ║
║ LYSSENKO LOOP:    RESOLVED                           ║
║ CODE CHANGES:     NONE                               ║
║ CONFIG CHANGES:   NONE                               ║
║                                                      ║
║ DO NOT MODIFY CORE                                   ║
╚══════════════════════════════════════════════════════╝

## CORE
runsvdir                 PASS
services                 12/12 RUN
Lysenko 8002             PASS / stable
Dashboard 8091           PASS
Dashboard 3000           PASS
Tubeteika 8088           PASS
Radio 8080               PASS
Utopia 1517              PASS
Cloudflared              PASS
Crond                    PASS
Watchdogs                PASS

## HTTP
8080                     200
8088                     200
8091                     200
8002                     200
1517                     200
3000                     200

## DATA
SQLite integrity         OK
DB SHA256                1e25a27e3c14ad9292b5aff3fdcd5f0040ad729fcca94201e3947efae7a36cac
Backup SHA256            MATCH

## KNOWN INCIDENT
Lysenko orphan           RESOLVED
Supervisor loop          RESOLVED
Application code change  NONE
Configuration change     NONE

## PENDING
Physical reboot/recovery test
  → выполняется обычной перезагрузкой Android
  → после загрузки: ~/AntiVavilon/bin/tch20-status
  → не восстанавливать вручную

## ПРАВИЛА
Запрещено: менять verify_server.py / dashboard.py / treasury_v2.py,
           схему antivavilon.db, добавлять сервисы в runsv —
           без конкретной управленческой задачи.
Разрешено: добавлять данные через штатный пайплайн,
           читать (tch20-status, SQLite, дашборд),
           резервировать (snapshot).

## СНЯТИЕ FREEZE
Только при появлении измеримой задачи:
  «Нужно X, потому что Y, ожидаемая выгода Z».

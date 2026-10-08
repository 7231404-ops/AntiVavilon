# CITADEL A18 // ТЧ-20 КОСТАНАЙ — ПАСПОРТ УЗЛА

Обновлён: 07.10.2026 16:25 (Костанай)

## 1. Архитектурное ядро
* **Супервизор процессов:** runit (termux-services) → crond + svlogd
* **Планировщик:** cronie (`crond -n -s` под надзором runsv)
* **Управление сервисом:** `sv status crond`, `sv restart crond`
* **Wake-lock:** termux-wake-lock (активен)
* **Автозагрузка:** ~/.termux/boot/start-citadel.sh (требует Termux:Boot)

## 2. Регламент (crontab)
* `*/5 * * * *` — control/radio_autoheal.sh
* `0  * * * *` — control/cron_heartbeat.sh
* `15 3 * * *` — control/backup_cold_vault.sh → logs/backup.log

## 3. Базы и бэкапы
* Базы: core/state.db, tch20_v2/data/tch20_ledger.db
* Холодный vault: backups/cold_vault/cold_vault_*.tar.gz
* Ротация: 14д (архивы), 7д (runit), 30д (*.log), потолок 15MB на безымянные логи

## 4. Журналы
* logs/cron_heartbeat.log — heartbeat (обрезка на 1200 строк)
* logs/backup.log — протокол ночного бэкапа
* logs/radio_autoheal.log — журнал сбоев эфира
* ~/AntiVavilon/var/log/crond/current — системный вывод svlogd crond

## 5. Эталоны
* docs/CITADEL_A18_SLIDES_v1.1.3.html
  SHA256: 7c266093f1bcdb0aeb66f8e46b50789ed8be5043fc8ad8cfc9f6ddcde0f39e59

## 6. Контроль
* Экспресс-статус: `citadel-status`
* Верификация бэкапа: `bash control/verify_cold_vault.sh`
* Последний ребут-тест: НЕ ПРОВОДИЛСЯ (Termux:Boot не установлен)

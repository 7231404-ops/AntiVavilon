#!/usr/bin/env bash
DB_PATH="$HOME/AntiVavilon/data/knowledge_base.db"

if [ ! -f "$DB_PATH" ]; then
    echo "[-] База данных не найдена: $DB_PATH"
    exit 1
fi

case "$1" in
    check)
        echo "[*] Проверка целостности индекса FTS5..."
        sqlite3 "$DB_PATH" "INSERT INTO ktz_incidents_fts(ktz_incidents_fts) VALUES('integrity-check');"
        [ $? -eq 0 ] && echo "[✓] Индекс FTS5 валиден и синхронизирован." || echo "[!] Ошибка целостности. Выполните: $0 rebuild"
        ;;
    rebuild)
        echo "[*] Пересборка полнотекстового индекса..."
        sqlite3 "$DB_PATH" "INSERT INTO ktz_incidents_fts(ktz_incidents_fts) VALUES('rebuild');"
        echo "[✓] Индекс успешно пересобран."
        ;;
    search)
        if [ -z "$2" ]; then
            echo "Использование: $0 search <запрос>"
            exit 1
        fi
        sqlite3 -header -column "$DB_PATH" \
          "SELECT i.id, i.incident_date, i.event_category, i.rolling_stock, i.responsible_person
           FROM ktz_incidents i
           JOIN ktz_incidents_fts f ON f.rowid = i.id
           WHERE ktz_incidents_fts MATCH '$2'
           ORDER BY i.incident_date DESC;"
        ;;
    list)
        sqlite3 -header -column "$DB_PATH" \
          "SELECT id, incident_date, location, event_category, responsible_person 
           FROM ktz_incidents 
           ORDER BY incident_date DESC;"
        ;;
    stats)
        sqlite3 -header -column "$DB_PATH" \
          "SELECT event_category, COUNT(*) as count 
           FROM ktz_incidents 
           GROUP BY event_category;"
        ;;
    *)
        echo "A18 Incident Engine CLI"
        echo "Использование:"
        echo "  $0 check          - Проверка целостности FTS5 (integrity-check)"
        echo "  $0 rebuild        - Принудительная переиндексация"
        echo "  $0 search <запрос> - Полнотекстовый поиск ($0 search 'букс* OR стрел*')"
        echo "  $0 list           - Список всех инцидентов"
        echo "  $0 stats          - Сводка по категориям происшествий"
        ;;
esac

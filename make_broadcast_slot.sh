#!/data/data/com.termux/files/usr/bin/bash
shopt -s nocaseglob nullglob

CONCAT_FILE="ffmpeg_concat.txt"
rm -f "$CONCAT_FILE"

declare -A USED_TRACKS
HOUR=$(date '+%H')

pick_track() {
    local dir="$1"
    local candidates=()
    
    for f in "$dir"/*.mp3; do
        if [[ -f "$f" && -z "${USED_TRACKS["$f"]}" ]]; then
            candidates+=("$f")
        fi
    done

    if [ ${#candidates[@]} -eq 0 ]; then
        candidates=("$dir"/*.mp3)
    fi

    if [ ${#candidates[@]} -gt 0 ]; then
        local chosen="${candidates[RANDOM % ${#candidates[@]}]}"
        USED_TRACKS["$chosen"]=1
        echo "file '$chosen'" >> "$CONCAT_FILE"
    fi
}

# Обязательный позывной часа
pick_track "station_id"

# Сетка в зависимости от часа
if [ "$HOUR" -ge 06 ] && [ "$HOUR" -lt 12 ]; then
    # Утренний эфир (6:00 - 12:00): Новости -> Погода -> Спонсоры -> Легкий стендап
    pick_track "news_weather"
    pick_track "commercial"
    pick_track "shows_standup"
elif [ "$HOUR" -ge 12 ] && [ "$HOUR" -lt 22 ]; then
    # Дневной/Вечерний эфир (12:00 - 22:00): Спектакли -> Спонсоры -> Наука -> Поздравления
    pick_track "shows_standup"
    pick_track "commercial"
    pick_track "personal"
    pick_track "commercial"
else
    # Ночной эфир (22:00 - 06:00): Ночной спецпроект / AI Podcast / Джаз / Techhouse
    pick_track "night_special"
    pick_track "commercial"
    pick_track "night_special"
fi

echo "=== Сформирован слот для [$HOUR:00] ==="
cat "$CONCAT_FILE"

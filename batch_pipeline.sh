#!/bin/bash
set -e

# Музыка: volume=0.35 (на 65% тише, голос выходит на передний план)
MUSIC_VOL=0.35

declare -A SCENARIOS_RU=(
  ["v1"]="Система A18 замкнута в кольцо. Автоблокировка перегона снята."
  ["v2"]="Спутниковый канал стабилен. Мощность тяговых агрегатов девяносто восемь процентов."
  ["v3"]="Внимание постам. Сквозной транзит высокой категории подтвержден."
  ["v4"]="Автопилот магистрали активен. Тормозные магистрали заряжены."
)

declare -A SCENARIOS_KK=(
  ["v1"]="Жол ашық. Бірінші бекеттен жөнелтуді бастаңыз."
  ["v2"]="Қауіпсіздік жүйесі қосылды. Қарқынды арттыруға рұқсат."
  ["v3"]="Бас диспетчер мақұлдады. Кедергісіз жасыл жол."
  ["v4"]="Тіркеу аяқталды. Түнгі бағыт бойынша қозғалысқа сәт сапар."
)

echo "=== ЗАПУСК КОНВЕЙЕРА ПРОДАКШНА ==="

for id in v1 v2 v3 v4; do
  echo ">>> Сборка серии: $id"
  
  # 1. Синтез речи с вариацией тембров
  edge-tts --voice ru-RU-DmitryNeural --text "${SCENARIOS_RU[$id]}" --write-media "/sdcard/DCIM/temp_ru_${id}.mp3"
  edge-tts --voice kk-KZ-DauletNeural --text "${SCENARIOS_KK[$id]}" --write-media "/sdcard/DCIM/temp_kk_${id}.mp3"
  
  OUT_FILE="/sdcard/DCIM/station_content_${id}.mp4"
  
  # 2. Сведение: музыка тише (0.35), ламповая сатурация, чистый радиообмен
  ffmpeg -y \
    -i /sdcard/DCIM/station_director_cut.mp4 \
    -i "/sdcard/DCIM/temp_ru_${id}.mp3" \
    -i "/sdcard/DCIM/temp_kk_${id}.mp3" \
    -filter_complex "\
    [0:a]volume=${MUSIC_VOL}[music_bg];\
    [1:a]adelay=1200|1200,highpass=f=320,lowpass=f=3800,acrusher=bits=11:mode=log:aa=1,volume=2.4[v_ru];\
    [2:a]adelay=12500|12500,highpass=f=320,lowpass=f=3800,acrusher=bits=11:mode=log:aa=1,volume=2.4[v_kk];\
    [v_ru][v_kk]amix=inputs=2:duration=longest,apad=whole_dur=30.02[radio_full];\
    [radio_full]asplit=2[radio_sc][radio_direct];\
    [music_bg][radio_sc]sidechaincompress=threshold=0.04:ratio=4:attack=15:release=250[music_ducked];\
    [music_ducked][radio_direct]amix=inputs=2:duration=longest[mix_raw];\
    [mix_raw]aeval=exprs='val(0)+0.20*tanh(val(0)*1.6)':c=same,\
    lowpass=f=16500,\
    equalizer=f=80:width_type=o:w=1.2:g=2.0,\
    loudnorm=I=-16:TP=-1.0:LRA=8,\
    atrim=0:30.02,asetpts=PTS-STARTPTS[aout]" \
    -map 0:v:0 -map "[aout]" -c:v copy -c:a aac -b:a 320k \
    "$OUT_FILE"
    
  # Очистка временных аудио
  rm -f "/sdcard/DCIM/temp_ru_${id}.mp3" "/sdcard/DCIM/temp_kk_${id}.mp3"
  
  # Индексация в галерее
  am broadcast -a android.intent.action.MEDIA_SCANNER_SCAN_FILE -d "file://$OUT_FILE" > /dev/null 2>&1
  echo ">>> Готово: $OUT_FILE"
done

echo "=== ВСЯ СЕРИЯ (4 РОЛИКА) СОБРАНА ==="

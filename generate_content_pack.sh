#!/bin/bash
set -e

# Музыка ровно на треть от оригинала — голос выходит на первый план
MUSIC_VOL=0.30

# Пак сценариев: Русский, Казахский, Английский (10 уникальных вариантов)
declare -A SCENARIOS_RU=(
  ["01"]="Система A18 замкнута в кольцо. Автоблокировка перегона снята."
  ["02"]="Спутниковый канал стабилен. Мощность тяговых агрегатов девяносто восемь процентов."
  ["03"]="Внимание постам. Сквозной транзит высокой категории подтвержден."
  ["04"]="Автопилот магистрали активен. Тормозные магистрали заряжены."
  ["05"]="Маршрут согласован на всем протяжении. Выходной светофор — зеленый."
  ["06"]="Телеметрия состава принята. Отклонений по осям и тележкам не обнаружено."
  ["07"]="Тяговый вектор зафиксирован. Энергосеть переведена в режим максимальной отдачи."
  ["08"]="Контроль стрелочных переводов передан бортовому ядру."
  ["09"]="Скоростной профиль обновлен. Разрешенная скорость увеличена до максимума перегона."
  ["10"]="Сквозной протокол закрыт. Магистраль работает в автономном цикле."
)

declare -A SCENARIOS_KK=(
  ["01"]="Жол ашық. Бірінші бекеттен жөнелтуді бастаңыз."
  ["02"]="Қауіпсіздік жүйесі қосылды. Қарқынды арттыруға рұқсат."
  ["03"]="Бас диспетчер мақұлдады. Кедергісіз жасыл жол."
  ["04"]="Тіркеу аяқталды. Түнгі бағыт бойынша қозғалысқа сәт сапар."
  ["05"]="Барлық бағыттамалар дайын. Құрамды толық қарқынмен жүргізіңіз."
  ["06"]="Кезекті блок-учаске бос. Қауіпсіз жылдамдық режимі сақталсын."
  ["07"]="Энергия жүйесі тұрақты. Негізгі желі бақылауда."
  ["08"]="Орталық диспетчер байланыста. Құрам бекітілген кестеде келеді."
  ["09"]="Магистральдік күзет расталды. Жол бойында кедергі жоқ."
  ["10"]="Соңғы нүктеге дейін тоқтаусыз бағыт бекітілді."
)

echo "=== ЗАПУСК ПАКЕТНОЙ ГЕНЕРАЦИИ (10 РОЛИКОВ) ==="

for id in 01 02 03 04 05 06 07 08 09 10; do
  echo "------------------------------------------------"
  echo ">>> [Генерация $id/10]: Синтез речи..."

  edge-tts --voice ru-RU-DmitryNeural --text "${SCENARIOS_RU[$id]}" --write-media "/sdcard/DCIM/temp_ru_${id}.mp3"
  edge-tts --voice kk-KZ-DauletNeural --text "${SCENARIOS_KK[$id]}" --write-media "/sdcard/DCIM/temp_kk_${id}.mp3"

  OUT_FILE="/sdcard/DCIM/station_release_${id}.mp4"
  echo ">>> [Рендер $id/10]: Сведение видео и аудио..."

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
    [music_bg][radio_sc]sidechaincompress=threshold=0.03:ratio=5:attack=15:release=250[music_ducked];\
    [music_ducked][radio_direct]amix=inputs=2:duration=longest[mix_raw];\
    [mix_raw]aeval=exprs='val(0)+0.20*tanh(val(0)*1.6)':c=same,\
    lowpass=f=16500,\
    equalizer=f=80:width_type=o:w=1.2:g=2.0,\
    loudnorm=I=-16:TP=-1.0:LRA=8,\
    atrim=0:30.02,asetpts=PTS-STARTPTS[aout]" \
    -map 0:v:0 -map "[aout]" -c:v copy -c:a aac -b:a 320k \
    "$OUT_FILE"

  rm -f "/sdcard/DCIM/temp_ru_${id}.mp3" "/sdcard/DCIM/temp_kk_${id}.mp3"
  am broadcast -a android.intent.action.MEDIA_SCANNER_SCAN_FILE -d "file://$OUT_FILE" > /dev/null 2>&1
  echo ">>> [Готово $id/10]: $OUT_FILE"
done

echo "================================================"
echo "ВСЯ ПАРТИЯ ИЗ 10 РОЛИКОВ УСПЕШНО СОБРАНА!"

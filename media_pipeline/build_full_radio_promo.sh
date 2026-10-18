#!/bin/bash
set -e

OUTPUT_DIR="$HOME/AntiVavilon/output"
VIDEO_RAW="$OUTPUT_DIR/oscilloscope_shorts.mp4"
FINAL_PROMO="$OUTPUT_DIR/radio102_announcer_promo.mp4"

VOICE_WAV="$OUTPUT_DIR/announcer.wav"
MUSIC_WAV="$OUTPUT_DIR/ambient_432.wav"
MIXED_AUDIO="$OUTPUT_DIR/mastered_audio.wav"

mkdir -p "$OUTPUT_DIR"

DURATION=$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$VIDEO_RAW" 2>/dev/null || echo "10")
DUR_INT=$(printf "%.0f" "$DURATION")
if [ "$DUR_INT" -lt 5 ]; then DUR_INT=5; fi
FADE_START=$((DUR_INT - 1))

echo "[1/3] Синтез речи диктора..."
SPEECH_TEXT="В эфире Радио сто два. Частота четыреста тридцать два герца. Контур стабилизации и ясности. Оставайтесь на нашей волне."

if command -v espeak >/dev/null 2>&1; then
    espeak -v ru -s 125 -p 32 "$SPEECH_TEXT" -w "$VOICE_WAV"
else
    echo "Предупреждение: espeak не найден, генерируется опорный тон."
    ffmpeg -y -f lavfi -i "sine=frequency=216:duration=$DUR_INT" -af "volume=-20dB" "$VOICE_WAV"
fi

echo "[2/3] Синтез гармонического пэда 432 Гц на ${DUR_INT}с..."
ffmpeg -y -f lavfi -i "sine=frequency=432:duration=$DUR_INT" \
       -f lavfi -i "sine=frequency=270:duration=$DUR_INT" \
       -f lavfi -i "sine=frequency=540:duration=$DUR_INT" \
       -filter_complex "[0:a][1:a][2:a]amix=inputs=3:dropout_transition=2,lowpass=f=850,volume=-16dB[music]" \
       -map "[music]" "$MUSIC_WAV"

echo "[3/3] Радио-мастеринг: компрессия голоса + ducking + afade..."
ffmpeg -y -i "$VOICE_WAV" -i "$MUSIC_WAV" \
       -filter_complex "\
       [0:a]volume=2.0,acompressor=threshold=0.12:ratio=4:attack=20:release=250[v_comp]; \
       [1:a]volume=0.35[m_pad]; \
       [v_comp][m_pad]amix=inputs=2:duration=longest,afade=t=out:st=$FADE_START:d=1[out_audio]" \
       -map "[out_audio]" "$MIXED_AUDIO"

echo "[+] Наложение мастер-звука на видеоряд осциллографа..."
ffmpeg -y -i "$VIDEO_RAW" -i "$MIXED_AUDIO" \
       -c:v copy -c:a aac -b:a 192k -shortest \
       "$FINAL_PROMO"

echo "[УСПЕШНО] Эфирный мастер-файл сформирован: $FINAL_PROMO"

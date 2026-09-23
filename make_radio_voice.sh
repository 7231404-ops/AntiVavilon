#!/bin/bash

# Голоса Edge-TTS: русский (Дмитрий/Светлана) и казахский (Даулет)
edge-tts --voice ru-RU-DmitryNeural --text "Контур A18 Sovereign Mesh активирован. Тяга в норме." --write-media /sdcard/DCIM/voice_ru.mp3
edge-tts --voice kk-KZ-DauletNeural --text "Бағыт ашық, басты жол таза. Қозғалысты бастаңыз." --write-media /sdcard/DCIM/voice_kk.mp3

# Сборка радиоэфира с таймингом и эффектом рации кабины
ffmpeg -y \
-i /sdcard/DCIM/voice_ru.mp3 \
-i /sdcard/DCIM/voice_kk.mp3 \
-filter_complex "\
[0:a]adelay=1500|1500,highpass=f=400,lowpass=f=3200,overdrive=6,volume=1.4[v1];\
[1:a]adelay=13000|13000,highpass=f=400,lowpass=f=3200,overdrive=6,volume=1.4[v2];\
[v1][v2]amix=inputs=2:duration=longest[voice_radio]" \
-c:a pcm_s16le /sdcard/DCIM/radio_dispatch.wav

echo "Радиообмен готов!"

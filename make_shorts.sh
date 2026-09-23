#!/bin/bash

# Создание 3 роликов с разными загадками
ffmpeg -f lavfi -i "sine=frequency=432:duration=10" -f lavfi -i "color=c=black:s=1080x1920:d=10" \
-vf "drawtext=text='MATH TEST':fontcolor=yellow:fontsize=80:x=(w-text_w)/2:y=200,drawtext=text='2 + 2 = 4':fontcolor=white:fontsize=70:x=(w-text_w)/2:y=600,drawtext=text='2 + 3 = 10':fontcolor=white:fontsize=70:x=(w-text_w)/2:y=750,drawtext=text='2 + 4 = 18':fontcolor=white:fontsize=70:x=(w-text_w)/2:y=900,drawtext=text='2 + 5 = ?':fontcolor=green:fontsize=90:x=(w-text_w)/2:y=1100,drawtext=text='Link in bio':fontcolor=gray:fontsize=50:x=(w-text_w)/2:y=1500,drawtext=text='claudecodeflow.gumroad.com':fontcolor=cyan:fontsize=40:x=(w-text_w)/2:y=1600" \
-c:v libx264 -c:a aac -pix_fmt yuv420p /sdcard/Download/math_short_3.mp4 -y

echo "Все видео сохранены в /sdcard/Download/"

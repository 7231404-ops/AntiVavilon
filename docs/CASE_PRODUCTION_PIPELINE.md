# Pipeline: Производство видео-кейсов Evidence Registry

1. **Холст (Excalidraw):** Zoom out с запасом 1-2 см. Инструмент Laser Pointer.
2. **Запись экрана:** Режим "Не беспокоить", хронометраж ~20 секунд. Фиксация в центре 1 сек.
3. **Сборка FFmpeg:** Замедление 1.6x под аудиосуфлёр:
   ffmpeg -y -i <REC.mp4> -i <AUDIO.mp3> -filter_complex "[0:v]setpts=1.6*PTS,scale=1080:2400:force_original_aspect_ratio=decrease,pad=1080:2400:(ow-iw)/2:(oh-ih)/2[v]" -map "[v]" -map 1:a -c:v libx264 -preset fast -crf 22 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest <OUT.mp4>
4. **Постер WebP:**
   ffmpeg -y -ss 00:00:01 -i <OUT.mp4> -vframes 1 -q:v 2 <POSTER.webp>

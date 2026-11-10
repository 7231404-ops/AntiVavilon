# Видео-фабрика A18 (Пункт 12 ПУЛЬТА)

## Что это
Сборка промо-ролика из исходного видео + аудиоподложки 432 Гц через ffmpeg.

## Как запустить
    bash control_panel.sh
    # выбрать пункт 12
    # выбрать номер видеофайла (1-5)

Или напрямую: `bash modules/video_factory/video_factory_menu.sh`

## Что делает
1. Ищет последние 5 mp4 в /sdcard/Movies/ и /sdcard/DCIM/ (WhatsApp, камера)
2. Показывает список с номерами
3. По выбору берёт видео + аудио `00_system_pips_top_hour_432hz.mp3`
4. Собирает через ffmpeg (перекодирует, накладывает аудио)
5. Сохраняет в `modules/video_factory/output/Tubeteika_Promo_432Hz.mp4`
6. Копирует экземпляр в `~/storage/shared/Download/`
## Требования
- ffmpeg (`pkg install ffmpeg`)
- Доступ к памяти: `termux-setup-storage` (уже сделано)
- Аудиофайл `00_system_pips_top_hour_432hz.mp3` (в content/audio/)

## Пример вывода (2026-10-18)
    [*] Исходное видео: /sdcard/Movies/WhatsApp/VID-20261008-WA0001.mp4
    [*] Аудиоподложка: 00_system_pips_top_hour_432hz.mp3
    [*] Длительность видеоряда: 91.697878 сек
    [✓] Ролик успешно собран: .../Tubeteika_Promo_432Hz.mp4 (7.6M)
    [✓] Экземпляр выгружен в Downloads

## Troubleshooting
- `permission denied` на /sdcard → `termux-setup-storage`
- `ffmpeg: command not found` → `pkg install ffmpeg`
- Аудио не найдено → `ls content/audio/*.mp3`
- Долгий рендер (>5 мин) → уменьшить длительность исходника
- Файл не появляется в Downloads → `ls -la ~/storage/shared/Download/`

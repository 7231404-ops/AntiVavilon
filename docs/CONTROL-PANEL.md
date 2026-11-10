# Главный Пульт A18 (control_panel.sh)

## Что это
Интерактивное меню управления системами A18 (B2B, B2C, LOG, FIN, RND, Media).
Запуск: `bash control_panel.sh` из корня проекта.

## 12 пунктов меню (проверено 2026-10-18)

| # | Пункт | Что делает | Файл/скрипт |
|---|-------|-----------|-------------|
| 1 | [B2B] КП логистам | Генерация КП для логистов Костаная (102 400 KZT) в буфер | content/leads/ |
| 2 | [DIG] Оффер 432 Гц | Цифровой аудиопакет 432 Гц (4 900 KZT) | modules/digital_goods/ |
| 3 | [B2C] Flame Diffuser | Листинг увлажнителя (8 900 KZT, маржа 6 500 KZT) | modules/ecommerce_engine/ |
| 4 | [B2C] A18-Pump | Листинг автокомпрессора (12 900 KZT, маржа 9 100 KZT) | modules/ecommerce_engine/ |
| 5 | [B2C] Smart Steam | Листинг отпаривателя (8 900 KZT, маржа 6 700 KZT) | modules/ecommerce_engine/ |
| 6 | [LOG] Лид-трекер | Интерактивная запись заявки в data/b2c_leads.csv | modules/ecommerce_engine/lead_logger.py |
| 7 | [SYS] База перевозчиков | Список ЛПР перевозчиков Костаная | data/carriers_kostanay.json |
| 8 | [FIN] Расчет маржи | Отчет и прогресс-бар до пула закупа 102 400 KZT | modules/ecommerce_engine/report.py |
| 9 | [RUN] Медиа | Список собранных файлов в output/ | ls output/ |
| 10 | [RCN] CRT-разведка | Экспресс-разведка IT-контура цели | modules/voice_gateway/run_recon_prompt.sh |
| 11 | [RAD] Музыка | Обновление ротации радиостанции | radio/update_music.sh |
| 12 | [VID] Видео-фабрика | Сборка промо-ролика с аудио 432 Гц через ffmpeg | modules/video_factory/video_factory_menu.sh |

## Особенности
- Пункты 1 и 9: копируют контент в буфер Android (termux-clipboard-set).
- Пункт 6: интерактивный, фиксирует заявки в data/b2c_leads.csv.
- Пункт 8: читает data/b2c_leads.csv, выводит накопленную маржу и шкалу выполнения цели 102 400 KZT.
- После выполнения выбранного действия скрипт завершает прогон.

## Проверка синтаксиса
```bash
bash -n control_panel.sh   # проверка без запуска (пустой вывод = OK)
bash control_panel.sh      # боевой интерактивный запуск
```

## Файлы
- control_panel.sh — основной диспетчер (case-меню 0-12).
- modules/ecommerce_engine/lead_logger.py — лид-трекер тестового спроса (0+0=1).
- modules/ecommerce_engine/report.py — финансовый отчет с прогресс-баром.
- content/leads/ — B2B офферы (версионируются в git).
- data/ — рабочие лиды и оперативные базы (в .gitignore).

## История
- 2026-10-18: полный аудит 12/12, пункты 6 и 8 верифицированы с базой b2c_leads.csv.
- 2026-10-18: пункт 1 перенаправлен из /storage/shared/ в content/leads/.
- 2026-10-18: .gitignore изолировал клиентские данные data/b2c_leads.csv.

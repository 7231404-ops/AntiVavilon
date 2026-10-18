#!/data/data/com.termux/files/usr/bin/bash
clear
echo "======================================================="
echo "        A18.SYSTEMS :: ГЛАВНЫЙ ПУЛЬТ УПРАВЛЕНИЯ        "
echo "======================================================="
echo " 1. [B2B] КП для логистов Костаная (102 400 KZT)"
echo " 2. [DIG] Оффер: Цифровой аудиопакет 432 Гц (4 900 KZT)"
echo " 3. [B2C] Листинг: Увлажнитель Flame Diffuser (8 900 KZT)"
echo " 4. [B2C] Листинг: Автокомпрессор A18-Pump (12 900 KZT)"
echo " 5. [B2C] Листинг: Отпариватель Smart Steam (8 900 KZT)"
echo " 6. [LOG] Зафиксировать заявку клиента (Лид-трекер)"
echo " 7. [SYS] База перевозчиков Костаная (5 ЛПР)"
echo " 8. [FIN] Пересчет партий и чистой маржи"
echo " 9. [RUN] Проверка целостности медиа и демо-аудио"
echo "10. [RCN] Экспресс-разведка IT-контура цели (CRT)"
echo "11. [RAD] Обновить музыку и ротацию радиостанции"
echo "12. [VID] Фабрика видео A18 (Монтаж промо-ролика)"
echo " 0. Выход"
echo "======================================================="
read -p "Выберите действие [0-12]: " act

case $act in
    1)
        cat ~/storage/shared/Download/A18_B2B_Logistics_Kostanay.txt 2>/dev/null || cat ~/AntiVavilon/modules/voice_gateway/A18_B2B_Logistics_Kostanay.txt | termux-clipboard-set
        echo "[✓] КП для логистики скопировано в буфер!"
        ;;
    2)
        bash ~/AntiVavilon/modules/ecommerce_engine/copy_relax_promo.sh
        ;;
    3)
        bash ~/AntiVavilon/modules/ecommerce_engine/copy_diffuser.sh
        ;;
    4)
        bash ~/AntiVavilon/modules/ecommerce_engine/copy_compressor.sh
        ;;
    5)
        bash ~/AntiVavilon/modules/ecommerce_engine/copy_listing.sh
        ;;
    6) python3 -m modules.ecommerce_engine.lead_logger; continue ;;
        python3 ~/AntiVavilon/modules/ecommerce_engine/lead_logger.py
        ;;
    7)
        cat ~/AntiVavilon/data/leads/kst_logistics_leads.csv
        ;;
    8) python3 -m modules.ecommerce_engine.report; continue ;;
        python3 ~/AntiVavilon/modules/ecommerce_engine/batch_calculator.py
        ;;
    9)
        ls -la ~/storage/shared/Download/A18_*
        ;;
    10)
        bash ~/AntiVavilon/modules/voice_gateway/run_recon_prompt.sh
        ;;
    11)
        bash ~/AntiVavilon/radio/update_music.sh
        ;;
    12)
        RAW_FILES=($(find /sdcard/Movies/ /sdcard/DCIM/ -maxdepth 2 -type f -name "*.mp4" 2>/dev/null | xargs ls -t 2>/dev/null | head -n 5))
        echo "Последние видеофайлы:"
        for i in "${!RAW_FILES[@]}"; do
            echo "$((i+1)). ${RAW_FILES[$i]}"
        done
        read -p "Выберите номер файла для сборки промо [1-5]: " vnum
        SELECTED_VID="${RAW_FILES[$((vnum-1))]}"
        if [ -n "$SELECTED_VID" ]; then
            bash ~/AntiVavilon/modules/video_factory/assemble_promo.sh "$SELECTED_VID" "Tubeteika_Promo_432Hz.mp4"
        fi
        ;;
    *)
        echo "Выход."
        ;;
esac

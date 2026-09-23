#!/bin/bash
OUT=~/AntiVavilon/tch20_demo.mp4
ffmpeg -y -f lavfi -i color=c=0x0f141c:s=1080x1920:d=10 -vf "
drawtext=text='A18 SOVEREIGN CONTOUR :: ТЧ-20 КОСТАНАЙ':fontcolor=0x00FF66:fontsize=44:x=(w-text_w)/2:y=260,
drawtext=text='Автономный контур учета простоев':fontcolor=0x00CCFF:fontsize=36:x=(w-text_w)/2:y=340,
drawtext=text='[100%] Опрос вибродатчиков букс и редукторов':fontcolor=0xFFCC00:fontsize=32:x=80:y=520,
drawtext=text='[100%] Сверка с диспетчерским графиком':fontcolor=0x00CCFF:fontsize=32:x=80:y=600,
drawtext=text='[100%] Верификация телеметрии узлов':fontcolor=0x00FF66:fontsize=32:x=80:y=680,
drawtext=text='ДИАГНОСТИЧЕСКАЯ КАРТА УЧАСТКА':fontcolor=0xFFEE55:fontsize=38:x=(w-text_w)/2:y=860,
drawtext=text='Маневровый ТЭМ-2 #114  | НОРМА     | +420 000 KZT':fontcolor=white:fontsize=30:x=80:y=960,
drawtext=text='Стрелочный перевод #12  | ОПТИМАЛЬНО| +150 000 KZT':fontcolor=white:fontsize=30:x=80:y=1040,
drawtext=text='Тяговый трансформатор Т1| БЕЗ СБОЕВ | +310 000 KZT':fontcolor=white:fontsize=30:x=80:y=1120,
drawtext=text='Шлюз AntiVavilon Core   | СИНХРОНИЯ | +180 000 KZT':fontcolor=white:fontsize=30:x=80:y=1200,
drawtext=text='ИНЦИДЕНТЫ ПРЕДОТВРАЩЕНЫ':fontcolor=0x00FF66:fontsize=42:x=(w-text_w)/2:y=1380,
drawtext=text='ЭКОНОМИЧЕСКИЙ ЭФФЕКТ: +1 060 000 KZT/смена':fontcolor=0xFF00FF:fontsize=36:x=(w-text_w)/2:y=1460
" -c:v libx264 -pix_fmt yuv420p -r 30 $OUT

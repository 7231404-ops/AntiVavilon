# -*- coding: utf-8 -*-
import sys
from datetime import datetime
from a18_bukvica_weight import BUKVICA_NUMS

def generate_pdf_text_report(company_name):
    name_lower = company_name.lower().replace(" ", "")
    total_weight = 0
    calculated_letters = []
    
    for char in name_lower:
        if char in BUKVICA_NUMS:
            weight = BUKVICA_NUMS[char]
            total_weight += weight
            calculated_letters.append(f"{char.upper()}({weight})")
                
    root_number = total_weight
    steps = []
    while root_number > 9:
        digits = [int(d) for d in str(root_number)]
        next_root = sum(digits)
        steps.append(f"{' + '.join(map(str, digits))} = {next_root}")
        root_number = next_root
        
    ladder_str = " → ".join(steps) if steps else str(total_weight)
    date_str = datetime.now().strftime('%d.%m.%Y')
    report_filename = f"audit_{name_lower}.txt"
    
    verdict = "🟢 ВЫСОКИЙ ПОТЕНЦИАЛ (Контур в Ладу)" if root_number in [1, 3, 7, 9] else "🟡 ТРЕБУЕТСЯ КОРРЕКЦИЯ (Обнаружены слепые зоны)"
    
    recommendation = (
        "Название обладает гармоничной числовой структурой. Коррекция не требуется. Рекомендуется запуск агрессивного маркетинга."
        if root_number in [1, 3, 7, 9] else
        "В структуре имени преобладают нулевые срезы или застойные числа. Рекомендуется точечная калибровка буквенного состава для вывода индекса в 1, 3, 7 или 9."
    )

    report_content = f"""==================================================
🏛️ ЭКСПЕРТНОЕ ЗАКЛЮЧЕНИЕ А18 | САКРАЛЬНЫЙ АУДИТ
==================================================
📅 Дата проведения анализа: {date_str}
🎯 Объект исследования:      "{company_name}"
👤 Эксперт-аналитик:         Сергей Петрович
--------------------------------------------------
📊 МАТЕМАТИЧЕСКИЙ РАСЧЕТ И МАТРИЦА ЛАДА:
🧬 Расшифровка буквиц:  {' + '.join(calculated_letters)}
📈 Абсолютный вес:       {total_weight}
💎 Индекс Лада:          {ladder_str}
--------------------------------------------------
📋 ВЕРДИКТ СИСТЕМЫ:
{verdict}

📌 РЕКОМЕНДАЦИИ:
{recommendation}

--------------------------------------------------
Сертифицировано локальным ядром Mustang v3.5
Anti-Babilon Systems 2026. Контроль удержан.
==================================================
"""

    with open(report_filename, 'w', encoding='utf-8') as f:
        f.write(report_content)
        
    print(f"[📋 ГЕНЕРАТОР] Экспертный бланк сформирован: {report_filename}")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        generate_pdf_text_report(sys.argv[1])
    else:
        generate_pdf_text_report("ОСИ Алтын")

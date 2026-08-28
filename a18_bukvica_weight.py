# -*- coding: utf-8 -*-
import sys

# Карта числовых значений древних буквиц (Аз=1, Веди=2, Глаголи=3 и т.д.)
BUKVICA_NUMS = {
    'а': 1, 'б': 0, 'в': 2, 'г': 3, 'д': 4, 'е': 5, 'ж': 0, 'з': 7, 'и': 8,
    'к': 20, 'л': 30, 'м': 40, 'н': 50, 'о': 70, 'п': 80, 'р': 100, 'с': 200,
    'т': 300, 'у': 400, 'ф': 500, 'х': 600, 'ц': 900, 'ч': 90, 'ш': 0, 'щ': 0,
    'ъ': 0, 'ы': 0, 'ь': 0, 'э': 0, 'ю': 0, 'я': 0
}

def calculate_sacral_weight(name):
    name_lower = name.lower().replace(" ", "")
    total_weight = 0
    calculated_letters = []
    
    for char in name_lower:
        if char in BUKVICA_NUMS:
            weight = BUKVICA_NUMS[char]
            total_weight += weight
            if weight > 0:
                calculated_letters.append(f"{char.upper()}({weight})")
        else:
            # Игнорируем или отсекаем символы, не входящие в матрицу лада
            pass
            
    # Применяем славянский свернутый счет (приведение к коренному числу)
    root_number = total_weight
    while root_number > 9:
        root_number = sum(int(digit) for digit in str(root_number))
        
    print("==================================================")
    print(f"🏛️ АНАЛИЗ МАТРИЦЫ БРЕНДА: '{name}'")
    print("==================================================")
    print(f"🧬 Живые буквицы: {' + '.join(calculated_letters)}")
    print(f"📊 Абсолютный цифровой вес: {total_weight}")
    print(f"💎 Коренной Индекс Лада (0+0=1): {root_number}")
    
    if root_number in [1, 3, 7, 9]:
        print("🟢 ЗАКЛЮЧЕНИЕ: Название находится в Ладу. Высокий потенциал монетизации.")
    else:
        print("🟡 ЗАКЛЮЧЕНИЕ: Обнаружены скрытые слепые зоны. Требуется калибровка.")
    print("==================================================")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        calculate_sacral_weight(sys.argv[1])
    else:
        # По умолчанию тестируем наше имя контура
        calculate_sacral_weight("АнтиВавилон")

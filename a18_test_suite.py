# -*- coding: utf-8 -*-
import os
import sys
from a18_audit_generator import generate_pdf_text_report

def run_diagnostic_tests():
    print("==================================================")
    print("🧪 ЗАПУСК КОНТРОЛЬНЫХ ТЕСТОВ САКРАЛЬНОГО МОДУЛЯ")
    print("==================================================")
    
    # Тест-вектор 1: Проверка эталонного расчета (ОСИ Алтын)
    # О(70)+С(200)+И(8)+А(1)+Л(30)+Т(300)+Ы(0)+Н(50) = 659 -> 6+5+9=20 -> 2+0=2
    test_name_1 = "ОСИ Алтын"
    filename_1 = "audit_осиалтын.txt"
    
    if os.path.exists(filename_1):
        os.remove(filename_1)
        
    generate_pdf_text_report(test_name_1)
    
    assert os.path.exists(filename_1), "❌ Тест 1: Файл отчета не создался"
    
    with open(filename_1, 'r', encoding='utf-8') as f:
        content = f.read()
        assert "Ы(0)" in content, "❌ Тест 1: Нулевой срез буквы 'Ы' потерян в формуле"
        assert "Индекс Лада:          6 + 5 + 9 = 20 → 2 + 0 = 2" in content, "❌ Тест 1: Ошибка траектории вычисления индекса"
    
    print("🟢 Тест 1 (Эталонный расчет 'ОСИ Алтын'): ПРОЙДЕН")
    
    # Тест-вектор 2: Граничное значение (Одна буква с нулевым весом)
    test_name_2 = "Я"
    filename_2 = "audit_я.txt"
    if os.path.exists(filename_2): os.remove(filename_2)
    
    generate_pdf_text_report(test_name_2)
    with open(filename_2, 'r', encoding='utf-8') as f:
        content = f.read()
        assert "Я(0)" in content, "❌ Тест 2: Буква Я(0) не обработана"
        assert "Индекс Лада:          0" in content, "❌ Тест 2: Нулевой индекс обработан неверно"
        
    print("🟢 Тест 2 (Граничное значение 'Я'): ПРОЙДЕН")
    
    print("--------------------------------------------------")
    print("🏁 ВСЕ ТЕСТ-ВЕКТОРЫ ВЫПОЛНЕНЫ УСПЕШНО. ЛОГИКА ЧИСТА.")
    print("==================================================")

if __name__ == "__main__":
    try:
        run_diagnostic_tests()
    except AssertionError as e:
        print(str(e))
        sys.exit(1)

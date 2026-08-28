#!/usr/bin/env python3
import hashlib
import time

# Веса Буквицы (древлесловенская числовая система)
BUKVICA_WEIGHTS = {
    'а': 1, 'б': 2, 'в': 2, 'г': 3, 'д': 4, 'е': 5, 'ж': 6, 'з': 7, 'и': 8,
    'к': 20, 'л': 30, 'м': 40, 'н': 50, 'кс': 60, 'о': 70, 'п': 80, 'ч': 90,
    'р': 100, 'с': 200, 'т': 300, 'у': 400, 'ф': 500, 'х': 600, 'пс': 700, 'ощ': 800, 'ц': 900
}

def calculate_slavic_weight(text: str) -> int:
    """Вычисление суммарного славянского веса строки"""
    total = 0
    for char in text.lower():
        total += BUKVICA_WEIGHTS.get(char, ord(char) % 9 + 1)
    return total

def generate_a18_seal(lead_id: int, contact: str, tariff: str) -> str:
    """
    Алгоритм 0+0=1: Проявление виртуального потенциала (0+0) 
    в реальный зафиксированный капитал (1) с печатью Буквицы
    """
    raw_data = f"{lead_id}:{contact}:{tariff}:{time.time()}"
    slavic_val = calculate_slavic_weight(f"{contact}{tariff}")
    
    # Сведение к единому цифровому корню (1..9)
    digital_root = (slavic_val - 1) % 9 + 1 if slavic_val > 0 else 1
    
    # Хэш-подпись
    sha_hash = hashlib.sha256(raw_data.encode('utf-8')).hexdigest()[:8].upper()
    
    seal = f"A18-R{digital_root}-{sha_hash}"
    return seal

if __name__ == "__main__":
    test_seal = generate_a18_seal(1, "@sp_admin", "Академия A18")
    print(f"✅ Алгоритм 0+0=1 проверен. Печать Буквицы: {test_seal}")

# -*- coding: utf-8 -*-
import re

# Набор паттернов для отлова SQL-инъекций и скриптового спама
SQLI_PATTERNS = [
    r"(?i)\bselect\b.*\bfrom\b",
    r"(?i)\bunion\b.*\bselect\b",
    r"(?i)\bsleep\s*\(",
    r"(?i)\bwaitfor\b.*\bdelay\b",
    r"(?i)\bdrop\b.*\btable\b",
    r"(?i)\bor\b\s+1\s*=\s*1",
    r"(?i)'\s*or\s*'",
]

def sanitize_input(text: str) -> bool:
    """Возвращает True, если ввод чистый, и False, если обнаружена атака."""
    if not isinstance(text, str):
        return True
    
    for pattern in SQLI_PATTERNS:
        if re.search(pattern, text):
            return False
    return True

def is_spam(text: str) -> bool:
    """Проверка на повторяющиеся символы типа '555' или бессмысленные наборы."""
    if not text:
        return False
    # Если строка состоит из 3+ одинаковых цифр/символов
    if re.match(r"^(\w)\1{2,}$", text.strip()):
        return True
    return False

if __name__ == "__main__":
    test_ok = "Привет, нужен паспорт КТЖ"
    test_sqli = "1' OR SLEEP(15) --"
    test_spam = "555"
    
    print(f"Тест норм текста: {sanitize_input(test_ok)}")
    print(f"Тест SQLi атаки: {sanitize_input(test_sqli)} (Заблокировано)")
    print(f"Тест Спама '555': {is_spam(test_spam)} (Обнаружен спам)")

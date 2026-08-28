def generate_secure_license_key(user_id: int) -> str:
    """
    Генерирует автономный 8-значный ключ.
    Математическое правило: сумма цифр ключа должна быть строго кратна 8 (Четный Исток).
    """
    base_str = str(user_id).zfill(7)[-7:]  # Берем 7 цифр ID
    digits = [int(d) for d in base_str]
    current_sum = sum(digits)

    # Ищем 8-ю цифру для замыкания круга кратности 8
    remainder = current_sum % 8
    last_digit = (8 - remainder) % 8

    secure_key = f"{base_str}{last_digit}"
    return secure_key

# Тестируем алгоритм на демонстрационном ID
test_id = 1234567
generated_key = generate_secure_license_key(test_id)

print("--- РЕЗУЛЬТАТ КОНТРОЛЬНОГО ТЕСТА ---")
print(f"Входной Telegram ID: {test_id}")
print(f"Сгенерированный ключ: {generated_key}")

# Эмуляция проверки внутри Kotlin-модуля VediManager (нативный Android)
digits_sum = sum(int(char) for char in generated_key)
is_valid_by_eight = (digits_sum % 8 == 0)

print(f"Сумма цифр ключа: {digits_sum}")
if is_valid_by_eight:
    print("Проверка кратности 8 (Четный счет): УСПЕШНО (Доступ открыт) 🟢")
else:
    print("Проверка кратности 8 (Четный счет): СБОЙ 🔴")
print("------------------------------------")

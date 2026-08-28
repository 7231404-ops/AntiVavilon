import re
import sys

def count_syllables(text):
    # Подсчет гласных звуков (славянская мера слога)
    vowels = "аеёиоуыэюяАЕЁИОУЫЭЮЯ"
    return sum(1 for char in text if char in vowels)

def align_to_even(phrase):
    # Алгоритм ЧЕТ: если слогов нечетное число, гармонизируем меру паузой
    phrase = phrase.strip()
    if not phrase:
        return ""
    syllables = count_syllables(phrase)
    if syllables % 2 != 0:
        return f"{phrase}.." # Добавляем полушаг (задержку дыхания) для четности
    return phrase

def process_text(input_text):
    # Очистка от мусора и разбивка на фразы
    raw_phrases = re.split(r'[.!?;\n]+', input_text)
    phrases = [p.strip() for p in raw_phrases if p.strip()]
    
    output = []
    output.append("=== ИСТОК (Зачин) ===")
    if len(phrases) > 0:
        output.append(f"Слышишь ли ты меня? [Пауза 2 сек]")
        output.append(f"{align_to_even(phrases[0])}. [Пауза 2 сек]")
    
    output.append("\n=== РАЗЛОМ (Противостояние суете) ===")
    # Группируем попарно (двустишия)
    for i in range(1, len(phrases) - 1, 2):
        if i + 1 < len(phrases):
            line1 = align_to_even(phrases[i])
            line2 = align_to_even(phrases[i+1])
            output.append(f"{line1} | {line2} [Пауза 2 сек]")
        else:
            output.append(f"{align_to_even(phrases[i])}. [Пауза 2 сек]")
            
    output.append("\n=== СЛОВО ТВЕРДО (Осознание) ===")
    if len(phrases) > 1:
        output.append(f"{align_to_even(phrases[-1])}. [Пауза 2 сек]")
    output.append("Так записано. Так пребудет.")
    
    return "\n".join(output)

if __name__ == "__main__":
    print("\n--- Введите исходный текст для переработки в лад (Ctrl+D для завершения) ---")
    try:
        user_input = sys.stdin.read()
        if user_input.strip():
            result = process_text(user_input)
            print("\n=== РЕЗУЛЬТАТ ОБРАБОТКИ ===")
            print(result)
            print("===========================\n")
        else:
            print("Ошибка: Пустой ввод.")
    except KeyboardInterrupt:
        print("\nПроцесс прерван.")

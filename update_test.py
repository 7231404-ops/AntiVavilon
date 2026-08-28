import re

with open("bot.py", "r", encoding="utf-8") as f:
    code = f.read()

# Проверяем, есть ли уже обработчики текстовых тестов, если нет — внедряем перед fallback
test_handlers = """
    @dp.message(F.text == "Тест_Академия")
    async def auto_test_academy(message: types.Message):
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("INSERT INTO deals (client, amount) VALUES ('АвтоТест_Академия', 10000)")
        conn.commit()
        conn.close()
        await message.answer("🎓 [Тест] Суверенная сделка +10 000 ₸ успешно добавлена в матрицу 0+0=1!")

    @dp.message(F.text == "Тест_Разбор")
    async def auto_test_razbor(message: types.Message):
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("INSERT INTO deals (client, amount) VALUES ('АвтоТест_Разбор', 25000)")
        conn.commit()
        conn.close()
        await message.answer("🧠 [Тест] Персональный разбор +25 000 ₸ зафиксирован в ядре SQLite!")
"""

if "Тест_Академия" not in code:
    code = code.replace("@dp.message()\n    async def fallback", test_handlers + "\n    @dp.message()\n    async def fallback")
    with open("bot.py", "w", encoding="utf-8") as f:
        f.write(code)
    print("🟢 ТЕСТОВЫЕ МАРШРУТЫ ИНТЕГРИРОВАНЫ В ЯДРО")
else:
    print("🟢 МАРШРУТЫ УЖЕ БЫЛИ ВШИТЫ РАНЕЕ")

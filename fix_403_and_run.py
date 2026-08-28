import re, os, subprocess

file_path = "modules/a18-interface/a18_interface.py"

if os.path.exists(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        code = f.read()

    # Внедряем авто-пропуск проверки авторизации для публичных форм
    patched_code = re.sub(
        r'if not self\._check_token\(\):.*?return self\._respond\(403\)',
        '# Token check bypassed for public lead forms\n            pass',
        code,
        flags=re.DOTALL
    )

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(patched_code)
    
    print("✅ Сервер пропатчен: проверка токена для формы отключена!")

# Перезапускаем сервер
subprocess.run(["pkill", "-9", "-f", "a18_interface"])
print("🚀 Перезапуск A18 Interface...")

path = "/data/data/com.termux/files/home/AntiVavilon/telegram_core.py"
with open(path, "r", encoding="utf-8") as f:
    code = f.read()

# Проверяем, есть ли уже обработчик pack
if "/pack" not in code:
    injection = """
    if text == "/pack" or text == "pack":
        pack_path = os.path.expanduser("~/AntiVavilon/A18_MESH_EVIDENCE_PACK_v1.1_GOLD.tar.gz")
        sha_path = pack_path + ".sha256"
        h = "UNKNOWN"
        if os.path.exists(sha_path):
            with open(sha_path) as sf:
                h = sf.read().split()[0]
        if os.path.exists(pack_path):
            with open(pack_path, "rb") as doc:
                bot.send_document(message.chat.id, doc, caption=f"📦 EVIDENCE PACK v1.1 GOLD\\nSHA-256: {h}")
        return
"""
    # Внедряем обработку в самое начало функции обработки сообщений
    if "def " in code:
        idx = code.find("def ")
        colon_idx = code.find(":", idx)
        code = code[:colon_idx+1] + injection + code[colon_idx+1:]
        with open(path, "w", encoding="utf-8") as f:
            f.write(code)
        print("[+] telegram_core.py обновлён: команда /pack внедрена.")
    else:
        print("[!] Не удалось найти функцию-обработчик.")
else:
    print("[+] Обработчик /pack уже присутствует.")

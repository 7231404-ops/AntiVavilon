#!/data/data/com.termux/files/usr/bin/bash
ENGINE="$HOME/AntiVavilon/modules/evidence_gate_engine.py"
cp "$ENGINE" "$ENGINE.bak"
echo "[+] Резервная копия сохранена: $ENGINE.bak"

python3 -c '
with open("'$ENGINE'", "r", encoding="utf-8") as f:
    code = f.read()

old_block = """        for svc in ["sales_bot.py", "gateway.py", "cloudflared", "a18_bot_listener.py"]:
            if svc in ps:
                running_svcs.append(svc)"""

new_block = """        # Актуальный стек сервисов runit и фоновых демонов A18 MESH
        target_svcs = ["a18-gateway", "a18-dispatcher", "a18-schema-guard", "gateway_hub.py", "postgres"]
        for svc in target_svcs:
            if svc in ps:
                running_svcs.append(svc)"""

if "a18-gateway" not in code:
    code = code.replace(old_block, new_block)
    # Корректируем условие PASS: если запущен хотя бы один системный шлюз/диспетчер
    code = code.replace("status = \"PASS\" if running_svcs else \"DEGRADED\"", "status = \"PASS\" if len(running_svcs) >= 2 else \"DEGRADED\"")
    with open("'$ENGINE'", "w", encoding="utf-8") as f:
        f.write(code)
    print("[OK] live_check успешно откалиброван под runit стек.")
else:
    print("[SKIP] live_check уже обновлен.")
'

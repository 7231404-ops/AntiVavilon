import sqlite3, subprocess, os, sys

def get_card(target):
    db_path = "/data/data/com.termux/files/home/billing.db"
    
    tunnel_url = "http://127.0.0.1:9005"
    for p in [
        "/data/data/com.termux/files/home/AntiVavilon/modules/billing/log-api-tunnel/current",
        "/data/data/com.termux/files/home/AntiVavilon/modules/billing/log-tunnel/current"
    ]:
        if os.path.exists(p):
            try:
                cmd = f"grep -o 'https://[-a-zA-Z0-9@:%._\\+~#=]\\+\\.lhr\\.life' {p} 2>/dev/null | tail -n 1"
                u = subprocess.check_output(cmd, shell=True, text=True).strip()
                if u:
                    tunnel_url = u
                    break
            except: pass

    if not os.path.exists(db_path):
        return f"❌ База {db_path} не найдена."

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("SELECT user_id, api_key, balance, currency FROM accounts WHERE user_id = ? OR api_key = ? LIMIT 1;", (target, target))
    row = cur.fetchone()
    conn.close()

    if not row:
        return f"❌ Клиент <code>{target}</code> не найден в базе."

    return (
        f"📋 <b>ДОСТУП К НЕЙРОСЕТЕВОМУ ШЛЮЗУ (B2B)</b>\n"
        f"━━━━━━━━━━━━━━━━━━━━━\n"
        f"👤 <b>Клиент:</b> <code>{row['user_id']}</code>\n"
        f"💰 <b>Депозит:</b> ${float(row['balance']):.2f} {row['currency']}\n"
        f"🔑 <b>API Key:</b> <code>{row['api_key']}</code>\n"
        f"🌐 <b>Base URL:</b> <code>{tunnel_url}/v1</code>\n"
        f"🤖 <b>Модель:</b> <code>qwen3-32b-a18</code>\n\n"
        f"💻 <b>Интеграция (Python):</b>\n"
        f"<pre>from openai import OpenAI\n\n"
        f"client = OpenAI(\n"
        f"    base_url='{tunnel_url}/v1',\n"
        f"    api_key='{row['api_key']}'\n)\n\n"
        f"res = client.chat.completions.create(\n"
        f"    model='qwen3-32b-a18',\n"
        f"    messages=[{{'role': 'user', 'content': 'Привет!'}}]\n)\n"
        f"print(res.choices[0].message.content)</pre>"
    )

if __name__ == "__main__":
    t = sys.argv[1] if len(sys.argv) > 1 else "client_kz"
    print(get_card(t))

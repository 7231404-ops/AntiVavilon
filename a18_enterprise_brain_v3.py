#!/usr/bin/env python3
import json, sqlite3, requests
from pathlib import Path

ROOT = Path.home() / "AntiVavilon"
DB = ROOT / "antivavilon.db"
PORT = 1818
API = f"http://127.0.0.1:{PORT}/v1/chat/completions"

def q(sql):
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute(sql)
    rows = cur.fetchall()
    cols = [d[0] for d in cur.description] if cur.description else []
    conn.close()
    return [dict(zip(cols, r)) for r in rows]

audits = q("SELECT action, COUNT(*) as cnt FROM audit_log GROUP BY action ORDER BY cnt DESC")
balances = q("SELECT SUM(amount_change) as total FROM balance_history")
clients = q("SELECT COUNT(*) as c, SUM(balance_usd) as total FROM clients")[0]

fail_summary = ", ".join([f"{a['action']}={a['cnt']}" for a in audits])

prompt = f"""Ты CTO A18.SYSTEMS. Только инфраструктура, не авто.

ДАННЫЕ:
- Фейлы за 7 дней: {fail_summary}. Топ: alert_daemon 29x (Cloudflare/Core down), alert_upstream 2x (401 Unauthorized)
- AI расходы: {balances[0]['total']} USD (копейки)
- Клиенты: {clients['c']}, баланс {clients['total']:.2f} USD

Задача: верни строго JSON без воды:
{{
  "similar_cases": 29,
  "average_effect": "+23% uptime",
  "best_pattern": "401 -> ротация токена, daemon down -> sv restart + cache",
  "recommendation": "Кэшировать deepseek в sovereign_core, ретрай 3x при 401",
  "reason": "29 daemon down доминируют, причина - нестабильный туннель и токены",
  "next_step": "Патч ai_gateway с exponential backoff"
}}
Исправь цифры на реальные из данных, но не упоминай ESP, DSG6, USB, CAN - это фонетика, не инфра.
"""

payload = {
  "model": "qwen2.5-0.5b",
  "messages": [
    {"role": "system", "content": "Ты отвечаешь только валидным JSON. Без объяснений."},
    {"role": "user", "content": prompt}
  ],
  "temperature": 0.2,
  "max_tokens": 350
}

r = requests.post(API, json=payload, timeout=45)
txt = r.json()["choices"][0]["message"]["content"]
print("RAW LLM:", txt[:500])

# extract JSON
import re
m = re.search(r"\{.*\}", txt, re.S)
data = json.loads(m.group(0)) if m else {"error": txt}

result = {
  "system": "A18.SYSTEMS",
  "module": "Enterprise Brain v3",
  "model": "qwen2.5-0.5b",
  "signals": {"fails": fail_summary, "clients": clients},
  "brain": data,
  "status": "LEARNING ACTIVE + LLM v3"
}

Path(ROOT / "public" / "enterprise_brain.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(result, ensure_ascii=False, indent=2))

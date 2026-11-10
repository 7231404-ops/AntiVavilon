#!/usr/bin/env python3
# perch_test.py - DeepSeek Flash vs Qwen Max via Perch
# Qwen Max только до 20.11.2026 12:00 ET. Секреты НЕ отправляем.
import os, re, time, json, sys
from pathlib import Path
BASE = Path.home() / "AntiVavilon"
VTR_TRACE = BASE / "docs/reports/vtr_trace.log"
def sanitize(text: str) -> str:
    block = ["wa_gateway", "auth_info_baileys", "lid-mapping", "bot_session", "cf_account_id", "admin_chat_id"]
    for b in block:
        if b in text.lower():
            raise ValueError(f"BLOCKED: {b} - не отправляем в Perch")
    text = re.sub(r"\b\d{10,12}\b", "[PHONE]", text)
    return text
MODELS = ["deepseek-v4.1-flash", "qwen-3.8-max"]
def call_perch(model: str, prompt: str):
    import subprocess
    safe_prompt = sanitize(prompt)
    start = time.time()
    try:
        res = subprocess.run(["perch-agent", "--model", model, safe_prompt], capture_output=True, text=True, timeout=120)
        out = res.stdout or res.stderr
        elapsed = time.time() - start
        tokens = max(1, len(out)//4)
        return {"model": model, "output": out[:2000], "elapsed": round(elapsed,2), "tok_s": round(tokens/elapsed,1) if elapsed>0 else 0, "via": "perch-cli"}
    except FileNotFoundError:
        pass
    except Exception as e:
        return {"model": model, "output": f"CLI error: {e}", "elapsed": 0, "tok_s": 0, "via": "error"}
    api_key = os.environ.get("PERCH_API_KEY", "")
    if not api_key:
        return {"model": model, "output": "No PERCH_API_KEY in env and no perch CLI. Export PERCH_API_KEY=... ", "elapsed": 0, "tok_s": 0, "via": "no-key"}
    try:
        import urllib.request
        payload = json.dumps({"model": model, "messages": [{"role":"user","content": safe_prompt}], "max_tokens": 800}).encode()
        req = urllib.request.Request("https://api.perchai.app/v1/chat/completions", data=payload, headers={"Authorization": f"Bearer {api_key}", "Content-Type":"application/json"})
        with urllib.request.urlopen(req, timeout=120) as r:
            data = json.loads(r.read())
            out = data["choices"][0]["message"]["content"]
            elapsed = time.time() - start
            tokens = max(1, len(out)//4)
            return {"model": model, "output": out, "elapsed": round(elapsed,2), "tok_s": round(tokens/elapsed,1), "via": "http"}
    except Exception as e:
        return {"model": model, "output": f"HTTP error: {e}", "elapsed": 0, "tok_s": 0, "via": "error"}
def main():
    prompt = sys.argv[1] if len(sys.argv)>1 else "Сгенерируй подводку 30 сек для Radio102 Костанай про логистику негабарита Костанай-Рудный, без телефонов и секретов."
    print(f"[*] Prompt: {sanitize(prompt)[:120]}")
    results = []
    for model in MODELS:
        print(f"\n=== {model} ===")
        r = call_perch(model, prompt)
        print(f"via={r['via']} elapsed={r['elapsed']}s tok/s~{r['tok_s']}")
        print(r["output"][:800])
        results.append(r)
    VTR_TRACE.parent.mkdir(parents=True, exist_ok=True)
    with open(VTR_TRACE, "a", encoding="utf-8") as f:
        f.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] PERCH_TEST prompt={prompt[:80]} results={json.dumps([{k: v for k,v in r.items() if k!='output'} for r in results], ensure_ascii=False)}\n")
    print(f"\n[OK] Saved to {VTR_TRACE}")
if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""TCH-20 // Дашборд казны узла — реальные данные, без хардкода"""
import http.server, socketserver, subprocess, sqlite3, os, re, json
from pathlib import Path
from datetime import datetime

PORT = 8091
DB = Path.home() / "AntiVavilon" / "antivavilon.db"
LOG = Path.home() / "AntiVavilon" / "treasury_cron.log"


def fmt(n):
    return f"{int(n):,}".replace(",", " ")

def get_treasury():
    c = sqlite3.connect(DB).cursor()
    c.execute("SELECT COUNT(*), COALESCE(SUM(price),0) FROM commercial_artifacts WHERE status='PAID'")
    p_cnt, p_sum = c.fetchone()
    c.execute("SELECT COUNT(*), COALESCE(SUM(amount_kzt),0) FROM orders WHERE status='ISSUED_CONFIRMED'")
    o_cnt, o_sum = c.fetchone()
    c.execute("SELECT COUNT(*), COALESCE(SUM(price),0) FROM commercial_artifacts WHERE status='ISSUED_UNPAID'")
    u_cnt, u_sum = c.fetchone()
    c.execute("SELECT COUNT(*), COALESCE(SUM(price),0) FROM commercial_artifacts WHERE status='REVOKED'")
    r_cnt, r_sum = c.fetchone()
    return {
        "paid": {"cnt": p_cnt, "sum": p_sum},
        "orders": {"cnt": o_cnt, "sum": o_sum},
        "unpaid": {"cnt": u_cnt, "sum": u_sum},
        "revoked": {"cnt": r_cnt, "sum": r_sum},
        "total": p_sum + o_sum,
    }

def get_history(limit=15):
    if not LOG.exists(): return []
    txt = LOG.read_text(encoding="utf-8", errors="ignore")
    txt = re.sub(r"\x1b\[[0-9;]*m", "", txt)  # стрипаем ANSI цвета
    entries = []
    for m in re.finditer(r"Время:\s+(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})[\s\S]*?ИТОГО РЕАЛЬНАЯ КАССА\s+(\d+)\s+([\d ]+)", txt):
        ts, cnt, total = m.group(1), int(m.group(2)), int(m.group(3).replace(" ",""))
        entries.append({"ts": ts, "cnt": cnt, "total": total})
    return entries[-limit:][::-1]

def check_proc(pattern, exact=False):
    try:
        args = ["pgrep"] + (["-x"] if exact else ["-f"]) + [pattern]
        out = subprocess.check_output(args, text=True, timeout=2).strip()
        return out.split()[0] if out else None
    except Exception:
        return None

def get_processes():
    return [
        {"name": "bot_showcase", "pid": check_proc("commercial/gateway/bot_showcase.py")},
        {"name": "verify_server", "pid": check_proc("verify_server.py")},
        {"name": "crond", "pid": check_proc("crond", exact=True)},
        {"name": "radio_engine", "pid": check_proc("radio_engine.py")},
        {"name": "mesh_watchdog", "pid": check_proc("mesh_watchdog_v4.py")},
    ]

def render_html():
    t = get_treasury()
    procs = get_processes()
    hist = get_history()
    now = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
    total = t["total"]
    p_pct = round(t["paid"]["sum"] * 100 / total, 1) if total else 0
    o_pct = round(t["orders"]["sum"] * 100 / total, 1) if total else 0

    procs_html = "".join(
        f'<div class="prow"><span class="pname">{p["name"]}</span>'
        f'<span class="pstat {"ok" if p["pid"] else "down"}">'
        f'{"✓ PID " + p["pid"] if p["pid"] else "✗ не найден"}</span></div>'
        for p in procs
    )
    hist_html = "".join(
        f'<div class="hrow"><span class="hts">{h["ts"]}</span>'
        f'<span class="hval">{fmt(h["total"])} ₸</span></div>'
        for h in hist
    ) or '<div class="empty">Журнал пуст</div>'

    return f"""<!DOCTYPE html>
<html lang="ru"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>TCH-20 // Казна</title>
<style>
  :root {{--bg:#07090e;--panel:#0d121d;--cyan:#00f0ff;--gold:#ffd700;--green:#00ff66;--red:#ff3366;--text:#c2d1e0}}
  *{{box-sizing:border-box;margin:0;padding:0}}
  body{{background:var(--bg);color:var(--text);font-family:-apple-system,'Roboto Mono',monospace;padding:16px;max-width:560px;margin:0 auto}}
  h1{{color:var(--cyan);font-size:13px;letter-spacing:3px;text-align:center;margin-bottom:4px}}
  .sub{{text-align:center;color:#4a5c70;font-size:10px;margin-bottom:16px;letter-spacing:1px}}
  .card{{background:var(--panel);border:1px solid rgba(0,240,255,.25);border-radius:12px;padding:16px;margin-bottom:12px}}
  .big{{color:var(--gold);font-size:42px;font-weight:bold;text-align:center;margin:6px 0}}
  .big-label{{text-align:center;color:#6e849e;font-size:10px;letter-spacing:2px}}
  .row{{display:flex;justify-content:space-between;padding:6px 0;font-size:11px;border-bottom:1px dashed rgba(255,255,255,.05)}}
  .row:last-child{{border:none}}
  .lbl{{color:#6e849e}} .val{{color:#fff;font-weight:bold}}
  .gold{{color:var(--gold)}} .green{{color:var(--green)}} .red{{color:var(--red)}}
  .prow{{display:flex;justify-content:space-between;font-size:11px;padding:4px 0}}
  .pname{{color:#8da4be}} .pstat.ok{{color:var(--green)}} .pstat.down{{color:var(--red)}}
  .hrow{{display:flex;justify-content:space-between;font-size:10px;padding:3px 0;border-bottom:1px dashed rgba(255,255,255,.03)}}
  .hts{{color:#6e849e}} .hval{{color:var(--cyan)}}
  .empty{{text-align:center;color:#4a5c70;font-size:10px;padding:8px}}
  .footer{{text-align:center;font-size:9px;color:#3e5066;margin-top:12px;letter-spacing:1px}}
  h2{{color:var(--cyan);font-size:10px;letter-spacing:2px;margin-bottom:8px;text-transform:uppercase}}
</style></head><body>
<h1>TCH-20 // КАЗНА УЗЛА</h1>
<div class="sub">Костанай · {now}</div>

<div class="card">
  <div class="big-label">ИТОГО UNION P&L</div>
  <div class="big">{fmt(total)} ₸</div>
  <div class="row"><span class="lbl">commercial_artifacts (PAID)</span><span class="val">{fmt(t["paid"]["sum"])} ₸ · {p_pct}%</span></div>
  <div class="row"><span class="lbl">orders (ISSUED_CONFIRMED)</span><span class="val">{fmt(t["orders"]["sum"])} ₸ · {o_pct}%</span></div>
  <div class="row"><span class="lbl">Ожидают оплаты</span><span class="val gold">{fmt(t["unpaid"]["sum"])} ₸ · {t["unpaid"]["cnt"]} шт</span></div>
  <div class="row"><span class="lbl">Отозвано</span><span class="val red">{fmt(t["revoked"]["sum"])} ₸ · {t["revoked"]["cnt"]} шт</span></div>
</div>

<div class="card"><h2>Процессы</h2>{procs_html}</div>
<div class="card"><h2>История запусков</h2>{hist_html}</div>

<div class="footer">обновлено {now} · автообновление 30 сек</div>
<script>setTimeout(()=>location.reload(),30000)</script>
</body></html>"""

class H(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            html = render_html().encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type","text/html; charset=utf-8")
            self.send_header("Content-Length",str(len(html)))
            self.end_headers()
            self.wfile.write(html)
        except Exception as e:
            self.send_response(500); self.end_headers()
            self.wfile.write(f"ERROR: {e}".encode())
    def log_message(self,*a): pass

if __name__ == "__main__":
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("0.0.0.0", PORT), H) as s:
        print(f"[+] Дашборд казны TCH-20 на порту {PORT}")
        s.serve_forever()

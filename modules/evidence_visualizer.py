import sys
import sqlite3
from pathlib import Path

WORKDIR = Path.home() / "AntiVavilon"
EVIDENCE_DB = WORKDIR / "antivavilon.db"
CHARTS_DIR = WORKDIR / "reports" / "charts"

def render_ascii_distribution(window_days: int = 30):
    with sqlite3.connect(EVIDENCE_DB, timeout=5) as conn:
        rows = conn.execute(f"""
            SELECT COALESCE(proof_level, 'N/A') as plevel, status, COUNT(*) as cnt
            FROM evidence_reports
            WHERE timestamp >= datetime('now', '-{window_days} days')
            GROUP BY proof_level, status
            ORDER BY cnt DESC;
        """).fetchall()
        
        total = conn.execute(f"""
            SELECT COUNT(*) 
            FROM evidence_reports 
            WHERE timestamp >= datetime('now', '-{window_days} days');
        """).fetchone()[0]

    if total == 0:
        print(f"📊 Нет данных за последние {window_days} дней.")
        return

    print(f"\n📊 **Распределение Proof-Level за {window_days} дней (Всего: {total}):**\n")
    max_bar_width = 30
    for plevel, stat, cnt in rows:
        pct = (cnt / total) * 100
        bar_len = int((cnt / total) * max_bar_width)
        bar = "█" * bar_len + "░" * (max_bar_width - bar_len)
        print(f"• `[{plevel:^7}]` {stat:<7} |{bar}| {cnt:>2} ({pct:>5.1f}%)")
    print()

def save_png_chart(output_file: str = "monthly_proof_levels.png", window_days: int = 30):
    try:
        import matplotlib
        matplotlib.use('Agg')  # Headless backend для Termux
        import matplotlib.pyplot as plt
    except ImportError:
        print("⚠️ Matplotlib не установлен. Используется терминальный вывод.")
        render_ascii_distribution(window_days)
        return

    with sqlite3.connect(EVIDENCE_DB, timeout=5) as conn:
        rows = conn.execute(f"""
            SELECT COALESCE(proof_level, 'N/A'), COUNT(*)
            FROM evidence_reports
            WHERE timestamp >= datetime('now', '-{window_days} days')
            GROUP BY proof_level;
        """).fetchall()

    if not rows:
        print(f"⚠️ Нет данных за последние {window_days} дней для построения графика.")
        return

    labels = [row[0] for row in rows]
    counts = [row[1] for row in rows]
    colors = ["#4A90E2", "#50E3C2", "#F5A623", "#D0021B", "#9013FE"][:len(labels)]

    plt.figure(figsize=(6, 6))
    plt.pie(counts, labels=labels, autopct='%1.1f%%', startangle=140, colors=colors)
    plt.title(f"A18 Proof Levels Distribution ({window_days} Days)")
    plt.axis("equal")

    out_path = CHARTS_DIR / output_file
    plt.savefig(out_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f"✅ График успешно сохранён: {out_path}")

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "ascii"
    if mode == "png":
        save_png_chart()
    else:
        render_ascii_distribution(30)

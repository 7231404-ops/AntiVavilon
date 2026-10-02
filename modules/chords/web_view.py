#!/usr/bin/env python3
import sqlite3
import os

DB_PATH = os.path.expanduser("~/AntiVavilon/data/chords/chords_catalog.db")

def render_html():
    if not os.path.exists(DB_PATH):
        return "<h1>База данных аккордов не найдена</h1>"
        
    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT id, title, artist, tuning, key_tone, content FROM songs ORDER BY id DESC")
        songs = cursor.fetchall()
        cursor.execute("SELECT chord_name, frets, fingers FROM chord_shapes")
        shapes = cursor.fetchall()

    shapes_html = "".join([
        f"<span style='display:inline-block;margin:4px;padding:4px 8px;background:#222;border:1px solid #444;border-radius:4px;'><b>{s[0]}</b>: <code>{s[1]}</code></span>"
        for s in shapes
    ])

    songs_html = ""
    for song in songs:
        songs_html += f"""
        <div style="background:#18181b; border:1px solid #27272a; border-radius:8px; padding:16px; margin-bottom:20px;">
            <h2 style="margin:0 0 8px 0; color:#38bdf8;">{song[1]} — <span style="color:#a1a1aa; font-size:18px;">{song[2]}</span></h2>
            <div style="font-size:14px; color:#a1a1aa; margin-bottom:12px;">
                Тональность: <b style="color:#facc15;">{song[4]}</b> | Строй: <b style="color:#4ade80;">{song[3]}</b>
            </div>
            <pre style="background:#09090b; padding:12px; border-radius:6px; color:#e4e4e7; font-family:monospace; line-height:1.5; overflow-x:auto;">{song[5]}</pre>
        </div>
        """

    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AntiVavilon // Каталог аккордов (432 Гц)</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background:#09090b; color:#f4f4f5; margin:0; padding:20px; }}
        .header {{ border-bottom:1px solid #27272a; padding-bottom:12px; margin-bottom:20px; }}
        h1 {{ font-size:22px; margin:0; color:#4ade80; }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🎸 АВТОНОМНЫЙ КАТАЛОГ АККОРДОВ // 432 Hz</h1>
        <p style="color:#71717a; margin:4px 0 12px 0;">Узел AntiVavilon • Kostanay</p>
        <div style="font-size:13px; color:#a1a1aa;">Сетка аппликатур: {shapes_html}</div>
    </div>
    {songs_html}
</body>
</html>"""

if __name__ == "__main__":
    html = render_html()
    os.makedirs(os.path.expanduser("~/AntiVavilon/web/static"), exist_ok=True)
    out_file = os.path.expanduser("~/AntiVavilon/web/static/chords.html")
    with open(out_file, "w", encoding="utf-8") as f:
        f.write(html)
    print("✅ Страница каталога успешно сгенерирована:", out_file)

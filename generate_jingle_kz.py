#!/usr/bin/env python3
import os
import asyncio

JINGLES_DIR = "/data/data/com.termux/files/home/AntiVavilon/media/jingles"
os.makedirs(JINGLES_DIR, exist_ok=True)

async def main():
    text = "Түбетейка радиосы. Еркін дала тынысы, барша қазақ еліне сәлем!"
    out = f"{JINGLES_DIR}/jingle_2.mp3"
    
    # 1. Попытка Edge-TTS с голосом AigulNeural / DauletNeural
    for voice in ["kk-KZ-AigulNeural", "kk-KZ-DauletNeural"]:
        try:
            import edge_tts
            comm = edge_tts.Communicate(text, voice)
            await comm.save(out)
            if os.path.exists(out) and os.path.getsize(out) > 1000:
                print(f"✅ Казахский джингл успешно готов ({voice}): {out}")
                return
        except Exception as e:
            pass

    # 2. Резервный Google TTS шлюз
    try:
        import urllib.request, urllib.parse
        params = urllib.parse.urlencode({'ie': 'UTF-8', 'q': text, 'tl': 'kk', 'client': 'gtx'})
        url = f"https://translate.google.com/translate_tts?{params}"
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=10) as resp, open(out, 'wb') as f:
            f.write(resp.read())
        print(f"✅ Казахский джингл создан через fallback: {out}")
    except Exception as e:
        print(f"⚠️ Ошибка: {e}")

if __name__ == "__main__":
    asyncio.run(main())

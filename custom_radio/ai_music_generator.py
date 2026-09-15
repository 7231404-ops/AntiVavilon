import os, math, struct, wave, subprocess

t_dir = os.path.join(os.path.dirname(__file__), 'tracks')
os.makedirs(t_dir, exist_ok=True)

def generate_432hz_ambient(fn, d=60):
    sr = 44100
    ns = int(sr * d)
    fs = int(sr * 3)
    f0, f1, f2, f3 = 432.0, 216.0, 648.0, 864.0
    wp = os.path.join(t_dir, f"{fn}.wav")
    mp = os.path.join(t_dir, f"{fn}.mp3")
    
    with wave.open(wp, 'w') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        buf = bytearray()
        for i in range(ns):
            t = i / sr
            lfo = 0.5 * (1.0 + math.sin(2.0 * math.pi * 0.05 * t))
            v = (0.4*math.sin(2*math.pi*f1*t) + 0.3*math.sin(2*math.pi*f0*t) + 0.15*math.sin(2*math.pi*f2*t) + 0.1*math.sin(2*math.pi*f3*t)) * lfo
            if i < fs: v *= (i / fs)
            elif i > (ns - fs): v *= ((ns - i) / fs)
            s = int(max(-32767, min(32767, v * 24000)))
            buf.extend(struct.pack('<h', s))
        wf.writeframes(buf)
        
    subprocess.run(['ffmpeg', '-y', '-i', wp, '-b:a', '192k', mp], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if os.path.exists(wp): 
        os.remove(wp)
    print(f"[OK] Сгенерирован 432 Гц трек: {mp}")

if __name__ == '__main__':
    generate_432hz_ambient('ai_track_432hz_1', 90)
    generate_432hz_ambient('ai_track_432hz_2', 120)

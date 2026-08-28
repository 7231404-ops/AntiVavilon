import os
import subprocess
import shutil

BASE_DIR = os.path.expanduser("~/AntiVavilon")
RADIO_DIR = os.path.join(BASE_DIR, "media/radio")
os.makedirs(RADIO_DIR, exist_ok=True)

TRACK_SPECS = [
    {
        "filename": "01_radio102_callsign_ident.mp3",
        "title": "Радио-102 • Эфирный позывной",
        "type": "ident",
        "duration": 12,
        "tones": [(440, 0, 0.4), (554.37, 0.4, 0.8), (659.25, 0.8, 1.2), (880, 1.2, 2.5)]
    },
    {
        "filename": "02_ambient_deep_space.mp3",
        "title": "A18 Ambient • Deep Space Kostanay",
        "type": "ambient",
        "duration": 45,
        "chords": [110, 164.81, 220, 329.63]
    },
    {
        "filename": "03_cyber_arpeggio_loop.mp3",
        "title": "AntiVavilon • Cyber Synthwave",
        "type": "synthwave",
        "duration": 35,
        "chords": [130.81, 196.00, 261.63, 392.00]
    },
    {
        "filename": "04_time_signal_top_hour.mp3",
        "title": "Сигнал точного времени • Костанай",
        "type": "time_pip",
        "duration": 10,
        "tones": [(1000, 0, 0.1), (1000, 1, 1.1), (1000, 2, 2.1), (1000, 3, 3.1), (1000, 4, 4.1), (1500, 5, 6.0)]
    },
    {
        "filename": "05_chillout_frequency_loop.mp3",
        "title": "A18 Chillout • 432Hz Harmonic Grid",
        "type": "chill",
        "duration": 50,
        "chords": [108, 216, 432, 648]
    }
]

def generate_ident(out_path, spec):
    tones_filter = []
    inputs = ""
    for idx, (freq, start, end) in enumerate(spec["tones"]):
        dur = round(end - start, 2)
        inputs += f"sine=frequency={freq}:duration={dur}[s{idx}];"
        tones_filter.append(f"[s{idx}]adelay={int(start*1000)}|{int(start*1000)}[d{idx}]")
    
    delays_str = ";".join(tones_filter)
    merged_in = "".join([f"[d{i}]" for i in range(len(spec["tones"]))])
    filter_graph = f"{inputs}{delays_str};{merged_in}amix=inputs={len(spec['tones'])}:dropout_transition=0,aecho=0.8:0.88:80:0.4,lowpass=f=3500[out]"
    
    cmd = [
        "ffmpeg", "-y",
        "-f", "lavfi", "-i", f"nullsrc=d={spec['duration']}",
        "-filter_complex", filter_graph,
        "-map", "[out]",
        "-c:a", "libmp3lame", "-b:a", "192k",
        out_path
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def generate_chord_synth(out_path, chords, duration):
    inputs = []
    for c in chords:
        inputs.extend(["-f", "lavfi", "-i", f"sine=frequency={c}:duration={duration}"])
    
    in_tags = "".join([f"[{i}:a]" for i in range(len(chords))])
    filter_graph = f"{in_tags}amix=inputs={len(chords)}:volume=0.25,tremolo=f=4:d=0.6,aecho=0.8:0.7:120:0.3,lowpass=f=2400[out]"
    
    cmd = ["ffmpeg", "-y"] + inputs + [
        "-filter_complex", filter_graph,
        "-map", "[out]",
        "-c:a", "libmp3lame", "-b:a", "192k",
        out_path
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def build_radio_pack():
    print("\n=======================================================")
    print("🎙 СТУДИЯ ЭФИРА РАДИО-102 • ЧИСТЫЙ СИНТЕЗ FFmpeg")
    print("=======================================================\n")
    
    for item in TRACK_SPECS:
        target_path = os.path.join(RADIO_DIR, item["filename"])
        print(f"🎵 Синтез дорожки: {item['title']} -> {item['filename']}")
        if "tones" in item:
            generate_ident(target_path, item)
        else:
            generate_chord_synth(target_path, item["chords"], item["duration"])

    total_files = len([f for f in os.listdir(RADIO_DIR) if f.endswith(".mp3") or f.endswith(".wav")])
    print(f"\n✅ Ротация успешно сформирована в: {RADIO_DIR}")
    print(f"📊 Доступно аудиодорожек для эфира: {total_files}\n")

if __name__ == "__main__":
    build_radio_pack()

#!/usr/bin/env python3
import subprocess
import os
import struct

def create_simple_midi(filename="jazz.mid"):
    # Создаем красивый джазовый септаккорд (Cmaj7)
    header = b'MThd\x00\x00\x00\x06\x00\x00\x00\x01\x00\x60'
    track_data = (
        b'\x00\x90\x3C\x60' +  # C4
        b'\x00\x90\x40\x60' +  # E4
        b'\x00\x90\x43\x60' +  # G4
        b'\x00\x90\x4B\x60' +  # B4
        b'\x83\x00\x80\x3C\x00' +
        b'\x00\x80\x40\x00' +
        b'\x00\x80\x43\x00' +
        b'\x00\x80\x4B\x00' +
        b'\x00\xFF\x2F\x00'
    )
    track = b'MTrk' + struct.pack('>I', len(track_data)) + track_data
    with open(filename, 'wb') as f:
        f.write(header + track)
    print(f"🎵 MIDI-партитура создана: {filename}")

if __name__ == "__main__":
    create_simple_midi()
    sf2_path = os.path.expanduser("~/AntiVavilon/soundfonts/default.sf2")
    output_mp3 = "music/real_piano_jazz.mp3"
    os.makedirs("music", exist_ok=True)

    print("🎹 Рендерим живой аккорд через банк сэмплов в MP3...")
    cmd = f"ffmpeg -y -i jazz.mid -soundfont {sf2_path} {output_mp3}"
    subprocess.run(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    if os.path.exists(output_mp3) and os.path.getsize(output_mp3) > 0:
        print(f"✅ Готово! Воспроизводим {output_mp3} через mpv...")
        subprocess.run(f"mpv {output_mp3}", shell=True)
    else:
        print("⚠️ Ошибка рендеринга. Проверяем аудио-движок...")

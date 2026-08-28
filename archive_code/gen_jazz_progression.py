#!/usr/bin/env python3
import math
import struct
import wave
import os

def gen_jazz_track():
    sample_rate = 44100
    bpm = 85
    beat_dur = 60 / bpm
    
    # Гармоническая последовательность ii - V - I - VI (в Герцах)
    chords = [
        # Dm7 (ii)
        {"freqs": [293.66, 349.23, 440.00, 523.25], "dur": beat_dur * 4},
        # G7 (V)
        {"freqs": [246.94, 329.63, 392.00, 440.00], "dur": beat_dur * 4},
        # Cmaj7 (I)
        {"freqs": [261.63, 329.63, 392.00, 493.88], "dur": beat_dur * 6},
    ]
    
    os.makedirs("music", exist_ok=True)
    out_path = "music/jazz_sketch.wav"
    
    audio_data = []
    print("🎷 Рендерим 12-секундную джазовую гармонию ii-V-I...")
    
    for chord in chords:
        num_samples = int(sample_rate * chord["dur"])
        freqs = chord["freqs"]
        
        for i in range(num_samples):
            t = i / sample_rate
            
            # Мягкое затухание каждого аккорда
            envelope = math.exp(-1.2 * t)
            sample = 0.0
            
            # Легкое перебирание струн (Strumming Effect - задержка между нотами)
            for idx, f in enumerate(freqs):
                note_delay = idx * 0.04
                if t > note_delay:
                    t_note = t - note_delay
                    env_note = math.exp(-1.5 * t_note)
                    # Физика струны
                    note = (
                        0.60 * math.sin(2 * math.pi * f * t_note) +
                        0.25 * math.sin(2 * math.pi * f * 2 * t_note) +
                        0.10 * math.sin(2 * math.pi * f * 3 * t_note)
                    ) * env_note
                    sample += note
            
            sample = (sample / len(freqs)) * 0.8
            sample = max(-1.0, min(1.0, sample))
            pcm_val = int(sample * 32767)
            audio_data.append(pcm_val)
            
    with wave.open(out_path, 'w') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        packed_data = bytearray()
        for sample in audio_data:
            packed_data.extend(struct.pack('<h', sample))
        wf.writeframes(packed_data)
        
    print(f"✅ Джазовый трек готов: {out_path}")

if __name__ == "__main__":
    gen_jazz_track()

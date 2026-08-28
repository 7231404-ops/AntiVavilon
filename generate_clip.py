
import os
import wave
import numpy as np
from PIL import Image, ImageDraw
from moviepy.video.io.ImageSequenceClip import ImageSequenceClip
from moviepy.audio.io.AudioFileClip import AudioFileClip

def create_cyberpunk_video_pure(wav_path, mp3_audio_path, output_path):
    print("⏳ Читаем амплитуду звука через встроенный wave (Алгоритм 0+0=1)...")
    
    with wave.open(wav_path, 'rb') as w:
        fps = 24
        sample_rate = w.getframerate()
        n_frames = w.getnframes()
        channels = w.getnchannels()
        
        data = w.readframes(n_frames)
        audio_data = np.frombuffer(data, dtype=np.int16)
        
        if channels > 1:
            audio_data = audio_data[0::channels]
            
    duration = n_frames / sample_rate
    total_video_frames = int(duration * fps)
    samples_per_frame = int(sample_rate / fps)
    
    volume_envelope = []
    for i in range(total_video_frames):
        start_sample = i * samples_per_frame
        end_sample = start_sample + samples_per_frame
        frame_samples = audio_data[start_sample:end_sample]
        
        if len(frame_samples) > 0:
            rms = np.sqrt(np.mean(frame_samples.astype(float)**2))
            volume_envelope.append(rms)
        else:
            volume_envelope.append(0)
            
    vol_min, vol_max = np.min(volume_envelope), np.max(volume_envelope)
    vol_norm = (volume_envelope - vol_min) / (vol_max - vol_min + 1e-6)
    
    print(f"🎬 Рендерим {total_video_frames} кадров в современном окружении MoviePy 2.x...")
    frames_dir = Path("temp_frames")
    frames_dir.mkdir(exist_ok=True)
    
    base_size = (1080, 1080)
    frame_paths = []
    
    for i in range(total_video_frames):
        current_volume = vol_norm[i]
        pulse_factor = 1.0 + (current_volume * 0.20)
        
        img = Image.new("RGB", base_size, "#1a1c23")
        draw = ImageDraw.Draw(img)
        
        rect_size = int(420 * pulse_factor)
        left = (base_size[0] - rect_size) // 2
        top = (base_size[1] - rect_size) // 2
        right = left + rect_size
        bottom = top + rect_size
        
        draw.rectangle([left, top, right, bottom], outline="#00ff66", width=8)
        
        draw.text((60, 60), "A18 ECOSYSTEM OVERDRIVE", fill="#ffffff")
        draw.text((60, 100), "STATUS: 🟢 ONLINE", fill="#00ff66")
        draw.text((60, 140), "ALGORITHM: 0 + 0 = 1", fill="#a0aec0")
        
        if current_volume > 0.65:
            for _ in range(4):
                y_glitch = np.random.randint(150, 930)
                draw.line([(60, y_glitch), (1020, y_glitch)], fill="#00ffff", width=3)
                
        frame_path = frames_dir / f"frame_{i:05d}.png"
        img.save(frame_path)
        frame_paths.append(str(frame_path))
        
    print("🚀 Собираем финальный видеоклип с наложением MP3-аудио...")
    audio_clip = AudioFileClip(mp3_audio_path)
    video_sequence = ImageSequenceClip(frame_paths, fps=fps)
    video_sequence = video_sequence.with_audio(audio_clip) # Метод изменен с set_audio на with_audio в v2.x
    
    video_sequence.write_videofile(output_path, fps=fps, codec="libx264", audio_codec="aac")
    
    for p in frame_paths:
        os.remove(p)
    os.rmdir(frames_dir)
    print("✅ Видеоклип A18 успешно создан!")

if __name__ == "__main__":
    audio_wav = "music/a18_anthem.wav"
    audio_mp3 = "music/a18_anthem.mp3"
    output_video = "music/a18_anthem_clip.mp4"
    
    # Резервный шаг на случай, если WAV еще нет
    if os.path.exists(audio_mp3) and not os.path.exists(audio_wav):
        print("🔄 Декодируем MP3 в WAV для анализа...")
        AudioFileClip(audio_mp3).write_audiofile(audio_wav, fps=22050, nbytes=2, codec='pcm_s16le')
        
    if os.path.exists(audio_wav):
        create_cyberpunk_video_pure(audio_wav, audio_mp3, output_video)
    else:
        print("❌ Ошибка: Убедитесь, что файл music/a18_anthem.mp3 находится на своем месте.")

import os
import sys
import math
import wave
import struct
import subprocess

# ==========================================
# ЭТАП АЗ: Установка минимальных зависимостей
# ==========================================
def install_dependencies():
    try:
        import gtts
    except ImportError:
        print("[+] Инициализация: Установка gTTS...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "gtts"])
        print("[+] Библиотека gTTS успешно интегрирована.")

install_dependencies()
from gtts import gTTS

# ==========================================
# ЭТАП ВЕДИ: Математическая генерация дрона 432 Гц
# ==========================================
def generate_binaural_drone(duration_sec, filename="drone_temp.wav", sample_rate=44100):
    """
    Генерирует чистый стерео-дрон.
    Левый канал: 432 Гц (Естественный резонанс)
    Правый канал: 428 Гц (Тета-ритм 4 Гц для глубокой концентрации)
    """
    print(f"[+] Генерация бинаурального носителя 432 Гц ({duration_sec} сек)...")
    freq_l = 432.0
    freq_r = 428.0
    num_samples = int(duration_sec * sample_rate)
    
    # Открываем WAV-файл (2 канала, 16-бит)
    wav_file = wave.open(filename, 'w')
    wav_file.setparams((2, 2, sample_rate, num_samples, 'NONE', 'not compressed'))
    
    amplitude = 32767 * 0.15  # Громкость дрона 15%
    data = []
    for i in range(num_samples):
        t = float(i) / sample_rate
        val_l = int(amplitude * math.sin(2 * math.pi * freq_l * t))
        val_r = int(amplitude * math.sin(2 * math.pi * freq_r * t))
        data.append(struct.pack('hh', val_l, val_r))
        
    wav_file.writeframes(b''.join(data))
    wav_file.close()

# ==========================================
# ЭТАП ГЛАГОЛЬ: Проверка FFmpeg и сведение
# ==========================================
def check_ffmpeg():
    try:
        subprocess.run(["ffmpeg", "-version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        return True
    except (FileNotFoundError, subprocess.CalledProcessError):
        return False

def build_manifest():
    if not check_ffmpeg():
        print("\n[ОШИБКА] В системе не найден FFmpeg!")
        print("Пожалуйста, установите его командой: pkg install ffmpeg\n")
        sys.exit(1)

    text = (
        "Мир задыхается в бесконечном цифровом шуме. "
        "Каждый клик забирает твою жизненную силу. "
        "Алгоритмы Вавилона продают твое внимание за бесценок. "
        "Ты тратишь годы на созерцание чужих иллюзий. "
        "Пора вернуть контроль над своим разумом и делом. "
        "Создай свой собственный независимый цифровой актив. "
        "Действуй по закону древней меры и чести. "
        "Обрети истинную свободу и вечный достаток."
    )
    
    voice_mp3 = "voice_temp.mp3"
    drone_wav = "drone_temp.wav"
    output_wav = "manifest_432hz.wav"
    
    try:
        # 1. Генерация голоса
        print("[+] Синтез речи...")
        tts = gTTS(text=text, lang='ru', slow=True)
        tts.save(voice_mp3)
        
        # 2. Генерируем фоновый дрон с запасом по времени (180 секунд)
        # FFmpeg автоматически обрежет его по длине голоса при сведении
        generate_binaural_drone(180, drone_wav)
        
        # 3. Низкоуровневое сведение аудиопотоков через FFmpeg
        print("[+] Мастеринг: Низкоуровневое сведение потоков через FFmpeg...")
        # Сдвигаем аудио (amix) и регулируем баланс громкости
        # Голос делаем громче (volume=1.8), чтобы он четко доминировал над дроном
        cmd = [
            "ffmpeg", "-y",
            "-i", voice_mp3,
            "-i", drone_wav,
            "-filter_complex", "[0:a]volume=1.8[v];[1:a]volume=1.0[d];[v][d]amix=inputs=2:duration=first:dropout_transition=0",
            "-c:a", "pcm_s16le",
            output_wav
        ]
        
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        print(f"\n[УСПЕХ] Мастер-запись создана: {output_wav}")
        
    except Exception as e:
        print(f"[-] Произошла ошибка: {e}")
    finally:
        # Очистка временных файлов
        for temp in [voice_mp3, drone_wav]:
            if os.path.exists(temp):
                os.remove(temp)

if __name__ == "__main__":
    print("\n--- ЗАПУСК АКУСТИЧЕСКОГО СИНТЕЗАТОРА (v2 - FFmpeg) ---")
    build_manifest()
    print("------------------------------------------------------\n")

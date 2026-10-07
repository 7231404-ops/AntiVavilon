import asyncio
import os
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from moviepy import VideoFileClip, AudioFileClip, VideoClip
from core.tts_engine import make_speech

VIDEO_BG_PATH = "media/video/stage_bg.mp4"
ART_PATH = "media/images/dj_cover.png"

def get_art_overlay():
    """Загружает постер и делает круглый аватар персонажа."""
    if os.path.exists(ART_PATH):
        try:
            img = Image.open(ART_PATH).convert('RGBA')
            w, h = img.size
            min_dim = min(w, h)
            crop_x = (w - min_dim) // 2
            crop_y = (h - min_dim) // 3
            img = img.crop((crop_x, crop_y, crop_x + min_dim, crop_y + min_dim)).resize((340, 340))
            
            mask = Image.new('L', (340, 340), 0)
            draw = ImageDraw.Draw(mask)
            draw.ellipse((0, 0, 340, 340), fill=255)
            
            avatar = Image.new('RGBA', (340, 340), (0, 0, 0, 0))
            avatar.paste(img, (0, 0), mask)
            return avatar
        except Exception:
            return None
    return None

def make_composite_frame(background_clip, avatar_img, text: str, duration: float):
    width, height = 1080, 1080
    
    def make_frame(t):
        # 1. Забираем кадр из видео-фона (если есть) или рисуем динамический неоновый фон
        if background_clip is not None:
            try:
                bg_frame = background_clip.get_frame(t % background_clip.duration)
                img = Image.fromarray(bg_frame).convert('RGB').resize((width, height))
            except Exception:
                img = Image.new('RGB', (width, height), color=(15, 20, 35))
        else:
            bg_r = int(18 + math.sin(t * 2) * 8)
            bg_g = int(12 + math.cos(t * 1.5) * 6)
            bg_b = int(35 + math.sin(t * 1.2) * 10)
            img = Image.new('RGB', (width, height), color=(bg_r, bg_g, bg_b))
        
        # 2. Полупрозрачная подложка
        overlay = Image.new('RGBA', (width, height), (0, 0, 0, 0))
        overlay_draw = ImageDraw.Draw(overlay)
        overlay_draw.rectangle([0, 520, width, height], fill=(5, 5, 20, 200))
        
        # Накладываем круглый арт-аватар по центру
        if avatar_img:
            pulse = int(abs(math.sin(t * 4)) * 6)
            overlay_draw.ellipse([370 - pulse, 120 - pulse, 710 + pulse, 460 + pulse], outline=(255, 215, 0), width=6)
            overlay.paste(avatar_img, (370, 120), avatar_img)
            
        img = Image.alpha_composite(img.convert('RGBA'), overlay).convert('RGB')
        draw = ImageDraw.Draw(img)
        
        # 3. Заголовок
        draw.text((70, 550), "🎙️ РАДИО 102 | ЦИФРОВОЙ БАРД", fill=(255, 215, 0))
        
        # 4. Текст сообщения
        words = text.split()
        lines, current_line = [], ""
        for word in words:
            if len(current_line + " " + word) <= 34:
                current_line += " " + word if current_line else word
            else:
                lines.append(current_line)
                current_line = word
        if current_line:
            lines.append(current_line)
            
        y_offset = 620
        for line in lines[:3]:
            draw.text((70, y_offset), line, fill=(255, 255, 255))
            y_offset += 55
            
        # 5. Живой акустический эквалайзер
        num_bars = 28
        bar_width = 20
        bar_gap = 10
        start_x = (width - (num_bars * (bar_width + bar_gap))) // 2
        base_y = 980
        
        for i in range(num_bars):
            bar_h = int(abs(math.sin(t * 8 + i * 0.35) * math.cos(t * 4 + i * 0.6)) * 140) + 12
            x1 = start_x + i * (bar_width + bar_gap)
            y1 = base_y - bar_h
            x2 = x1 + bar_width
            y2 = base_y
            
            color = (0, int(200 + i * 2), 255)
            draw.rectangle([x1, y1, x2, y2], fill=color)
            
        return np.array(img)
        
    return make_frame

async def create_video_clip(text: str, output_mp4: str, voice_key: str = "ru_male") -> str:
    os.makedirs("media/output", exist_ok=True)
    temp_audio = "media/audio/temp_speech.mp3"
    
    await make_speech(text, temp_audio, voice_key=voice_key)
    audio = AudioFileClip(temp_audio)
    duration = audio.duration
    
    bg_clip = None
    if os.path.exists(VIDEO_BG_PATH):
        try:
            bg_clip = VideoFileClip(VIDEO_BG_PATH)
        except Exception as e:
            print(f"⚠️ Предупреждение: Не удалось открыть {VIDEO_BG_PATH}, используем внутренний фон. {e}")
            bg_clip = None
        
    avatar = get_art_overlay()
    
    frame_gen = make_composite_frame(bg_clip, avatar, text, duration)
    clip = VideoClip(frame_gen, duration=duration).with_audio(audio)
    
    clip.write_videofile(
        output_mp4,
        fps=20,
        codec="libx264",
        audio_codec="aac",
        logger=None
    )
    
    audio.close()
    if bg_clip is not None:
        bg_clip.close()
    clip.close()
    return output_mp4

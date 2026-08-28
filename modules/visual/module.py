import os
from core.a18_module import BaseModule
from core.a18_context import A18Context
from modules.visual.ai_editor import generate_radio_script
from modules.visual.tts_engine import synthesize_speech
from modules.visual.video_builder import build_video_post

class Module(BaseModule):
    def __init__(self, context: A18Context):
        super().__init__(name="visual", context=context)

    async def start(self):
        print("[Visual Module] Модуль видеогенератора 'AntiVavilon & Радио-102' активен.")
        self.registry.register("visual_service", self)
        self.bus.subscribe("visual:generate", self.on_generate_event)

    async def on_generate_event(self, event_name: str, data: dict):
        raw_text = data.get("prompt", "")
        lang = data.get("lang", "ru")
        chat_id = data.get("chat_id")
        output_name = data.get("output_name", "video_output")

        print(f"[Visual] Старт полного цикла рендеринга ({lang}): '{raw_text}'")
        
        # 1. Текст диктора (Gemini API)
        script = await generate_radio_script(raw_text, lang=lang)

        # 2. Озвучка (Edge-TTS)
        audio_path = f"media/output/{output_name}.mp3"
        video_path = f"media/output/{output_name}.mp4"
        tts_ok = await synthesize_speech(script, audio_path, lang=lang)

        # 3. Рендеринг MP4-видеопоста (FFmpeg)
        if tts_ok:
            video_ok = await build_video_post(audio_path, video_path, script_text=script)
            
            await self.bus.publish("visual:completed", {
                "script": script,
                "audio_path": audio_path,
                "video_path": video_path if video_ok else None,
                "chat_id": chat_id,
                "lang": lang,
                "status": "SUCCESS"
            })

    async def stop(self):
        print("[Visual Module] Модуль Visual остановлен.")

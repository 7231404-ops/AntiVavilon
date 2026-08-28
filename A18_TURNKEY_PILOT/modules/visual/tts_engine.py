import edge_tts

VOICES = {
    "ru": "ru-RU-DmitryNeural",
    "kk": "kk-KZ-AigulNeural"
}

async def synthesize_speech(text: str, output_audio_path: str, lang: str = "ru") -> bool:
    voice = VOICES.get(lang, VOICES["ru"])
    try:
        communicate = edge_tts.Communicate(text, voice)
        await communicate.save(output_audio_path)
        print(f"[TTS] Аудио успешно сгенерировано: {output_audio_path}")
        return True
    except Exception as e:
        print(f"[TTS Error] Ошибка синтеза речи: {e}")
        return False

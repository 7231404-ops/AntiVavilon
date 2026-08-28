import os
import json
import re
import logging
import urllib.request
from collections import Counter
from typing import Dict, Any, List

# Настраиваем логгер для агента
logger = logging.getLogger("context_agent")

def safe_parse_json(raw_response: str) -> dict | None:
    """
    Извлекает JSON из ответа AI и проверяет наличие обязательных ключей.
    """
    # Ищем JSON-блок внутри текста (может быть в ```json ... ``` или просто {...})
    match = re.search(r'```json\s*(\{.*?\})\s*```', raw_response, re.DOTALL)
    if not match:
        match = re.search(r'(\{.*\})', raw_response, re.DOTALL)
    if not match:
        logger.warning("JSON не найден в ответе")
        return None

    try:
        data = json.loads(match.group(1))
    except json.JSONDecodeError as e:
        logger.error(f"Ошибка парсинга JSON: {e}")
        return None

    # Проверяем наличие обязательных ключей
    if not all(k in data for k in ["events_detected", "questions_for_reflection"]):
        logger.warning("Отсутствуют обязательные ключи в JSON")
        return None

    return data

class ContextMirrorAgent:
    def __init__(self, store=None):
        self.store = store
        self.api_key = os.getenv("OPENAI_API_KEY")
        self.gemini_key = os.getenv("GEMINI_API_KEY")

    def analyze_stream(self, user_text: str) -> Dict[str, Any]:
        if self.gemini_key:
            try:
                return self._gemini_analyze(user_text)
            except Exception as e:
                logger.error(f"Gemini ошибка: {e}, переключаюсь на OpenAI или fallback")
        if self.api_key:
            try:
                return self._openai_analyze(user_text)
            except Exception as e:
                logger.error(f"OpenAI ошибка: {e}, переключаюсь на fallback")
        return self._fallback_analyze(user_text)

    def _fallback_analyze(self, user_text: str) -> Dict[str, Any]:
        text_lower = user_text.lower()
        events = []
        tags = []

        # Существующие правила fallback оставляем без изменений
        if any(w in text_lower for w in ['проект', 'дедлайн', 'аврал', 'работа', 'завал', 'напряжение', 'спал', 'устал', 'стресс', 'перегруз', 'цейтнот']):
            events.append({
                "event_description": "Рабочий стресс / высокая нагрузка",
                "interpretation": "Давление из-за сроков и объёма работы",
                "emotional_shift": "Тревога, раздражение",
                "behavioral_shift": "Избегание сложных решений, прокрастинация",
                "bodily_response": "Нарушение сна, напряжение в плечах",
                "tags": ["тревога", "усталость", "работа"]
            })
            tags.extend(["тревога", "усталость", "работа"])

        if any(w in text_lower for w in ['отношения', 'конфликт', 'поссорился', 'друг', 'обида', 'избегаю', 'ссора', 'партнёр', 'не ценят', 'игнорируют']):
            events.append({
                "event_description": "Конфликт в близких отношениях",
                "interpretation": "Меня не ценят / не слышат / разрыв контакта",
                "emotional_shift": "Обида, закрытость, избегание",
                "behavioral_shift": "Снижение инициативы в общении, самоизоляция",
                "bodily_response": "Усталость, желание уединения",
                "tags": ["отношения", "конфликт", "избегание"]
            })
            tags.extend(["отношения", "конфликт", "избегание"])

        if not events:
            events.append({
                "event_description": "Неявное событие",
                "interpretation": "Возможно, я его не заметил",
                "emotional_shift": "Неопределённый фон",
                "behavioral_shift": "Без изменений",
                "bodily_response": "Обычно",
                "tags": ["неявное"]
            })
            tags.append("неявное")

        questions = [
            "Как изменился ваш подход к работе за последнюю неделю? Есть ли решения, которые вы откладываете?",
            "В каких отношениях вы чувствуете потерю контроля, но не говорите об этом?",
            "Что вы делаете, чтобы восстановить силы? От чего из этого вы могли бы отказаться?"
        ]
        return {
            "events_detected": events,
            "questions_for_reflection": questions
        }

    def generate_report(self, events: List[Dict[str, Any]]) -> str:
        if not events:
            return "Нет новых событий для анализа."

        lines = ["## Контекстный отчёт за период\n"]
        all_tags = []
        for e in events:
            desc = e.get("event_description", "Событие")
            interp = e.get("interpretation", "")
            lines.append(f"- **{desc}**: {interp}")
            lines.append(f"  . Сдвиг: {e.get('emotional_shift', '')}")
            lines.append(f"  . Поведение: {e.get('behavioral_shift', '')}")
            all_tags.extend(e.get("tags", []))

        if all_tags:
            lines.append("\n### Повторяющиеся темы:")
            counts = Counter(all_tags)
            for tag, cnt in counts.most_common(5):
                lines.append(f"- {tag} ({cnt} раз)")

        return "\n".join(lines)

import re
import re

from a18_model_gateway import GatewayError, ask


AI_BUTTON = "☁️ AI-черновик"
AI_COMMAND = "/ai"
MAX_PROMPT_LENGTH = 6000
MAX_MESSAGE_LENGTH = 3700

AI_SYSTEM = (
    "Ты создаёшь рабочие коммерческие черновики для A18.SYSTEMS "
    "в Казахстане. A18.SYSTEMS — исполнитель, а не объект аудита. "
    "Audit Growth OS — предварительный аудит управляемости предприятия: "
    "цели, процессы, данные, показатели, узкие места, контур принятия "
    "решений и план улучшений. Не называй его сертификационным, правовым, "
    "финансовым или аудитом промышленной безопасности. "
    "Не придумывай цены, сроки, гарантии, нормативы, квалификацию команды, "
    "факты о клиенте и результаты проверок. Не заявляй соответствие "
    "стандартам без подтверждённого задания. Если данных недостаточно, "
    "задавай вопросы или пиши [ТРЕБУЕТ СОГЛАСОВАНИЯ]. Валюта — тенге. "
    "Пиши обычным текстом для Telegram без Markdown-символов. "
    "Итог всегда требует проверки оператором."
)

_SECRET_PATTERNS = (
    re.compile(r"\b\d{8,12}:[A-Za-z0-9_-]{30,}\b"),
    re.compile(r"\b(?:cfat_|cfut_)[A-Za-z0-9_-]{20,}\b"),
    re.compile(r"\b(?:sk-|key-|token-)[A-Za-z0-9_-]{16,}\b"),
    re.compile(r"BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY"),
    re.compile(
        r"(?i)\b(?:password|passwd|secret|token|api[_-]?key)"
        r"\s*[:=]\s*\S{8,}"
    ),
)


def _contains_secret(text):
    return any(pattern.search(text) for pattern in _SECRET_PATTERNS)


def _help_text():
    return (
        "☁️ AI-ЧЕРНОВИК\n"
        "────────────────────────\n"
        "Отправьте запрос одной строкой:\n\n"
        "/ai Подготовь структуру КП для аудита топливного склада\n\n"
        "Не отправляйте токены, пароли, персональные данные "
        "и закрытые документы."
    )


def register_ai_draft_handlers(
    bot,
    is_authorized_operator,
    is_duplicate_message,
):
    def show_help(message):
        if is_duplicate_message(message):
            return
        if not is_authorized_operator(message):
            return
        bot.send_message(message.chat.id, _help_text())

    def handle_ai(message):
        if is_duplicate_message(message):
            return
        if not is_authorized_operator(message):
            return

        raw = (message.text or "").strip()
        parts = raw.split(maxsplit=1)

        if len(parts) != 2 or not parts[1].strip():
            bot.send_message(message.chat.id, _help_text())
            return

        prompt = parts[1].strip()

        if len(prompt) > MAX_PROMPT_LENGTH:
            bot.send_message(
                message.chat.id,
                f"🔴 Запрос слишком длинный: максимум "
                f"{MAX_PROMPT_LENGTH} символов.",
            )
            return

        if _contains_secret(prompt):
            bot.send_message(
                message.chat.id,
                "🔴 Запрос заблокирован: обнаружены признаки "
                "секрета или учётных данных.",
            )
            return

        waiting = bot.send_message(
            message.chat.id,
            "☁️ Формирую черновик через Cloudflare…",
        )

        try:
            result = ask(
                prompt,
                provider_name="cloudflare",
                system=AI_SYSTEM,
                sensitive=False,
            )
        except GatewayError as error:
            bot.edit_message_text(
                f"🔴 AI-шлюз: {error}",
                message.chat.id,
                waiting.message_id,
            )
            return
        except Exception as error:
            print(
                "[AI] Непредвиденная ошибка: "
                f"{type(error).__name__}"
            )
            bot.edit_message_text(
                "🔴 AI-шлюз временно недоступен.",
                message.chat.id,
                waiting.message_id,
            )
            return

        answer = result["text"].strip()
        if len(answer) > MAX_MESSAGE_LENGTH:
            answer = (
                answer[:MAX_MESSAGE_LENGTH]
                + "\n\n…черновик сокращён для Telegram"
            )

        response = (
            "☁️ AI-ЧЕРНОВИК\n"
            "────────────────────────\n"
            + answer
            + "\n\n⚠️ Требует проверки оператором."
        )

        bot.edit_message_text(
            response,
            message.chat.id,
            waiting.message_id,
        )

    bot.register_message_handler(
        show_help,
        func=lambda message: (
            bool(message.text)
            and message.text.strip() == AI_BUTTON
        ),
    )
    bot.register_message_handler(
        handle_ai,
        commands=["ai"],
    )

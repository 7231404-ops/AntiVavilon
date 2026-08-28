#!/usr/bin/env python3
"""A18.SYSTEMS multi-provider model gateway.

Safe defaults:
- no API call happens without an explicit provider and prompt;
- API keys are read only from environment variables;
- prompt text is never written to the audit log;
- sensitive prompts are restricted to the local provider unless explicitly allowed.
"""

from __future__ import annotations

import argparse
import json
import os
import socket
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


VERSION = "1.1.1"
ROOT = Path(__file__).resolve().parent
AUDIT_PATH = ROOT / "logs" / "model_gateway.jsonl"
DEFAULT_SYSTEM = (
    "Ты — аналитический помощник A18.SYSTEMS. Отвечай по-русски, точно и кратко. "
    "Не выдумывай факты, документы, цифры или результаты проверок."
)
REMOTE_PROVIDERS = {"openai", "kimi", "qwen", "cloudflare"}


class GatewayError(RuntimeError):
    """Expected gateway failure with a user-readable message."""


@dataclass(frozen=True)
class Provider:
    name: str
    api_style: str
    base_url: str
    model: str
    api_key: str
    timeout: int
    account_id: str = ""

    @property
    def configured(self) -> bool:
        if not self.model:
            return False
        if self.name == "cloudflare":
            return bool(self.api_key and self.account_id)
        return self.name == "local" or bool(self.api_key)


def _env(name: str, default: str = "") -> str:
    return os.getenv(name, default).strip()


def _timeout() -> int:
    raw = _env("A18_AI_TIMEOUT", "120")
    try:
        value = int(raw)
    except ValueError as exc:
        raise GatewayError("A18_AI_TIMEOUT должен быть целым числом") from exc
    if not 5 <= value <= 600:
        raise GatewayError("A18_AI_TIMEOUT должен быть от 5 до 600 секунд")
    return value


def _cloudflare_max_tokens() -> int:
    raw = _env("A18_CLOUDFLARE_MAX_TOKENS", "768")
    try:
        value = int(raw)
    except ValueError as exc:
        raise GatewayError(
            "A18_CLOUDFLARE_MAX_TOKENS должен быть целым числом"
        ) from exc
    if not 64 <= value <= 4096:
        raise GatewayError(
            "A18_CLOUDFLARE_MAX_TOKENS должен быть от 64 до 4096"
        )
    return value


def providers() -> dict[str, Provider]:
    timeout = _timeout()
    return {
        "openai": Provider(
            name="openai",
            api_style="responses",
            base_url=_env("A18_OPENAI_BASE_URL", "https://api.openai.com/v1"),
            model=_env("A18_OPENAI_MODEL", "gpt-5.6"),
            api_key=_env("OPENAI_API_KEY"),
            timeout=timeout,
        ),
        "kimi": Provider(
            name="kimi",
            api_style="chat",
            base_url=_env("A18_KIMI_BASE_URL", "https://api.moonshot.cn/v1"),
            model=_env("A18_KIMI_MODEL", "kimi-k3"),
            api_key=_env("MOONSHOT_API_KEY"),
            timeout=timeout,
        ),
        "qwen": Provider(
            name="qwen",
            api_style="chat",
            base_url=_env(
                "A18_QWEN_BASE_URL",
                "https://dashscope-us.aliyuncs.com/compatible-mode/v1",
            ),
            model=_env("A18_QWEN_MODEL"),
            api_key=_env("DASHSCOPE_API_KEY"),
            timeout=timeout,
        ),
        "cloudflare": Provider(
            name="cloudflare",
            api_style="cloudflare",
            base_url=_env(
                "A18_CLOUDFLARE_BASE_URL",
                "https://api.cloudflare.com/client/v4/accounts",
            ),
            model=_env(
                "A18_CLOUDFLARE_MODEL",
                "@cf/meta/llama-3.1-8b-instruct-fast",
            ),
            api_key=_env("CLOUDFLARE_API_TOKEN"),
            timeout=timeout,
            account_id=_env("CLOUDFLARE_ACCOUNT_ID"),
        ),
        "local": Provider(
            name="local",
            api_style="chat",
            base_url=_env("A18_LOCAL_BASE_URL", "http://127.0.0.1:11434/v1"),
            model=_env("A18_LOCAL_MODEL"),
            api_key=_env("A18_LOCAL_API_KEY", "local"),
            timeout=timeout,
        ),
    }


def _validate_url(provider: Provider) -> None:
    parsed = urllib.parse.urlparse(provider.base_url)
    if not parsed.scheme or not parsed.hostname:
        raise GatewayError(f"Некорректный base URL для {provider.name}")

    if provider.name in REMOTE_PROVIDERS and parsed.scheme != "https":
        raise GatewayError(f"Внешний провайдер {provider.name} должен использовать HTTPS")

    if provider.name == "local":
        local_hosts = {"127.0.0.1", "localhost", "::1"}
        if parsed.hostname not in local_hosts and _env("A18_ALLOW_LAN_LOCAL", "0") != "1":
            raise GatewayError(
                "Локальный URL разрешён только на этом устройстве. "
                "Для доверенного LAN установите A18_ALLOW_LAN_LOCAL=1"
            )


def _audit(provider: Provider, status: str, elapsed_ms: int, error: str = "") -> None:
    AUDIT_PATH.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "time": datetime.now(timezone.utc).isoformat(),
        "provider": provider.name,
        "model": provider.model,
        "status": status,
        "elapsed_ms": elapsed_ms,
    }
    if error:
        record["error"] = error[:300]
    with AUDIT_PATH.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(record, ensure_ascii=False) + "\n")


def _post_json(provider: Provider, endpoint: str, payload: dict[str, Any]) -> dict[str, Any]:
    url = provider.base_url.rstrip("/") + endpoint
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {provider.api_key}",
        "User-Agent": f"A18-Model-Gateway/{VERSION}",
    }
    request = urllib.request.Request(url, data=body, headers=headers, method="POST")

    try:
        with urllib.request.urlopen(request, timeout=provider.timeout) as response:
            raw = response.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        details = exc.read().decode("utf-8", errors="replace")[:500]
        raise GatewayError(f"{provider.name}: HTTP {exc.code}: {details}") from exc
    except urllib.error.URLError as exc:
        raise GatewayError(f"{provider.name}: сеть недоступна: {exc.reason}") from exc
    except (TimeoutError, socket.timeout) as exc:
        raise GatewayError(f"{provider.name}: превышено время ожидания") from exc

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise GatewayError(f"{provider.name}: получен некорректный JSON") from exc
    if not isinstance(data, dict):
        raise GatewayError(f"{provider.name}: неожиданный формат ответа")
    return data


def _parse_responses(data: dict[str, Any]) -> str:
    chunks: list[str] = []
    for item in data.get("output", []):
        if not isinstance(item, dict) or item.get("type") != "message":
            continue
        for content in item.get("content", []):
            if isinstance(content, dict) and content.get("type") == "output_text":
                text = content.get("text")
                if isinstance(text, str):
                    chunks.append(text)
    if not chunks:
        raise GatewayError("OpenAI не вернул текстовый ответ")
    return "\n".join(chunks).strip()


def _parse_chat(data: dict[str, Any], provider_name: str) -> str:
    try:
        content = data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise GatewayError(f"{provider_name}: в ответе отсутствует текст") from exc
    if not isinstance(content, str) or not content.strip():
        raise GatewayError(f"{provider_name}: получен пустой ответ")
    return content.strip()


def ask(
    prompt: str,
    *,
    provider_name: str,
    system: str = DEFAULT_SYSTEM,
    sensitive: bool = False,
) -> dict[str, Any]:
    prompt = prompt.strip()
    if not prompt:
        raise GatewayError("Запрос не может быть пустым")
    if len(prompt) > 200_000:
        raise GatewayError("Запрос слишком длинный: максимум 200 000 символов")

    all_providers = providers()
    if provider_name not in all_providers:
        raise GatewayError(f"Неизвестный провайдер: {provider_name}")
    provider = all_providers[provider_name]
    if not provider.configured:
        raise GatewayError(
            f"Провайдер {provider_name} не настроен: "
            "отсутствует модель, API-ключ или Account ID"
        )
    if sensitive and provider_name in REMOTE_PROVIDERS:
        if _env("A18_ALLOW_REMOTE_SENSITIVE", "0") != "1":
            raise GatewayError(
                "Конфиденциальный запрос заблокирован для внешнего API. "
                "Используйте local или явно разрешите A18_ALLOW_REMOTE_SENSITIVE=1"
            )

    _validate_url(provider)
    started = time.monotonic()
    try:
        if provider.api_style == "responses":
            data = _post_json(
                provider,
                "/responses",
                {"model": provider.model, "instructions": system, "input": prompt},
            )
            text = _parse_responses(data)

        elif provider.api_style == "cloudflare":
            account = urllib.parse.quote(provider.account_id, safe="")
            model = urllib.parse.quote(provider.model, safe="@/")
            payload = {
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": prompt},
                ],
                "max_tokens": _cloudflare_max_tokens(),
            }
            data = _post_json(
                provider,
                f"/{account}/ai/run/{model}",
                payload,
            )
            if data.get("success") is not True:
                raise GatewayError(
                    f"cloudflare: запрос отклонён: {data.get('errors', [])}"
                )
            result = data.get("result")
            if not isinstance(result, dict):
                raise GatewayError("cloudflare: отсутствует объект result")
            response_text = result.get("response")
            if isinstance(response_text, str) and response_text.strip():
                text = response_text.strip()
            else:
                text = _parse_chat(result, provider.name)

        else:
            payload: dict[str, Any] = {
                "model": provider.model,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": prompt},
                ],
            }
            if provider.name == "kimi" and provider.model == "kimi-k3":
                payload["reasoning_effort"] = _env("A18_KIMI_REASONING", "low")
            data = _post_json(provider, "/chat/completions", payload)
            text = _parse_chat(data, provider.name)
    except GatewayError as exc:
        elapsed = int((time.monotonic() - started) * 1000)
        _audit(provider, "error", elapsed, str(exc))
        raise

    elapsed = int((time.monotonic() - started) * 1000)
    _audit(provider, "ok", elapsed)
    return {
        "provider": provider.name,
        "model": provider.model,
        "elapsed_ms": elapsed,
        "text": text,
    }


def _status() -> int:
    print(f"A18 MODEL GATEWAY v{VERSION}")
    print("=" * 58)
    for provider in providers().values():
        state = "READY" if provider.configured else "NOT CONFIGURED"
        model = provider.model or "—"
        print(f"{provider.name:8} | {state:14} | {model}")
    print("=" * 58)
    print("Платные запросы этой командой не выполнялись.")
    return 0


def _read_prompt(parts: list[str]) -> str:
    if parts:
        return " ".join(parts)
    if sys.stdin.isatty():
        raise GatewayError("Передайте текст запроса после команды ask или через stdin")
    return sys.stdin.read()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="A18 multi-provider AI gateway")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("status", help="показать настройку без сетевых запросов")

    ask_parser = sub.add_parser("ask", help="отправить один запрос выбранной модели")
    ask_parser.add_argument("prompt", nargs="*", help="текст запроса")
    ask_parser.add_argument(
        "--provider",
        choices=("openai", "kimi", "qwen", "cloudflare", "local"),
        default=_env("A18_AI_PROVIDER"),
        help="провайдер; либо задайте A18_AI_PROVIDER",
    )
    ask_parser.add_argument("--system", default=DEFAULT_SYSTEM)
    ask_parser.add_argument(
        "--sensitive",
        action="store_true",
        help="пометить запрос конфиденциальным",
    )
    ask_parser.add_argument("--json", action="store_true", help="вывести JSON")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        if args.command == "status":
            return _status()
        if not args.provider:
            raise GatewayError("Укажите --provider или задайте A18_AI_PROVIDER")
        result = ask(
            _read_prompt(args.prompt),
            provider_name=args.provider,
            system=args.system,
            sensitive=args.sensitive,
        )
        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            print(result["text"])
            print(
                f"\n— {result['provider']} / {result['model']} / "
                f"{result['elapsed_ms']} мс",
                file=sys.stderr,
            )
        return 0
    except GatewayError as exc:
        print(f"🔴 {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

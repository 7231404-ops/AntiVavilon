import subprocess
import shlex
import os

MODEL_PATH = os.path.expanduser("~/AntiVavilon/models/qwen2.5-0.5b-instruct-q4_k_m.gguf")
LLAMA_CLI = os.path.expanduser("~/AntiVavilon/llama.cpp/build/bin/llama-cli")

def ask_local_llm(user_input: str) -> str:
    if not os.path.exists(MODEL_PATH) or not os.path.exists(LLAMA_CLI):
        return "⚠️ Ошибка: Модель или движок llama-cli не найдены."

    # ChatML разметка для строгой фиксации роли
    prompt = (
        f"<|im_start|>system\n"
        f"Ты — Surzhik AI, суверенный редактор радиоэфира AntiVavilon OS. "
        f"Отвечай кратко, емко, без упоминания Alibaba Cloud.<|im_end|>\n"
        f"<|im_start|>user\n{user_input}<|im_end|>\n"
        f"<|im_start|>assistant\n"
    )

    cmd = f'{LLAMA_CLI} -m {MODEL_PATH} -p {shlex.quote(prompt)} -n 96 -c 512 --no-display-prompt'

    try:
        res = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=20)
        output = res.stdout.strip()
        
        # Очистка системного вывода llama-cli
        if "<|im_start|>assistant" in output:
            output = output.split("<|im_start|>assistant")[-1]
        output = output.replace("<|im_end|>", "").strip()

        return output if output else "🎙️ Эфирный контур на связи."
    except Exception as e:
        return f"⚠️ Ошибка LLM: {e}"

if __name__ == '__main__':
    print("🧠 Проверка фиксации роли Surzhik AI:")
    print(ask_local_llm("Представься и дай позывной для эфира."))

import os
import asyncio

async def generate_offline_radio_text(text: str, lang: str = "ru") -> str:
    model_path = os.path.expanduser("~/llama.cpp/models/qwen2.5-coder-1.5b.gguf")
    bin_path = os.path.expanduser("~/llama.cpp/build/bin/llama-completion")
    
    if not os.path.exists(model_path) or not os.path.exists(bin_path):
        return text

    if lang == "kk":
        prompt = (
            "<|im_start|>system\n"
            "Сен 'Тюбитейка FM' радио жүргізушісісің. 1 қысқа сөйлеммен құттықтау мәтінін жаз.\n\n"
            "Мысал:\n"
            "Сұраныс: Асқарды туған күнімен құттықта\n"
            "Диктор: Тюбитейка FM толқынында! Асқарды туған күнімен шын жүректен құттықтаймыз, зор денсаулық тілейміз!\n<|im_end|>\n"
            f"<|im_start|>user\nСұраныс: {text}\n<|im_end|>\n"
            "<|im_start|>assistant\nДиктор:"
        )
    else:
        prompt = (
            "<|im_start|>system\n"
            "Ты — ведущий радио 'Тюбитейка FM'. Напиши ровно 1 яркую фразу радио-поздравления.\n\n"
            "Пример:\n"
            "Запрос: Поздравь Марата с юбилеем от коллег\n"
            "Диктор: На волне Тюбитейка FM! От всего коллектива передаём горячие поздравления для Марата с юбилеем, только побед и драйва!\n<|im_end|>\n"
            f"<|im_start|>user\nЗапрос: {text}\n<|im_end|>\n"
            "<|im_start|>assistant\nДиктор:"
        )

    cmd = [
        bin_path,
        "-m", model_path,
        "-p", prompt,
        "-c", "1024",
        "-t", "4",
        "-n", "50",
        "--temp", "0.4",
        "--top-p", "0.8",
        "--repeat-penalty", "1.3",
        "--no-conversation"
    ]

    try:
        proc = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.DEVNULL
        )
        stdout, _ = await proc.communicate()
        raw_output = stdout.decode("utf-8", errors="ignore").strip()

        if "Диктор:" in raw_output:
            result = raw_output.split("Диктор:")[-1].strip()
        elif "assistant" in raw_output:
            result = raw_output.split("assistant")[-1].strip()
        else:
            result = raw_output

        result = result.replace("<|im_end|>", "").replace("<|im_start|>", "").strip()
        first_line = result.split("\n")[0].strip()
        return first_line if first_line else text
    except Exception as e:
        print(f"⚠️ Ошибка локального ИИ: {e}")
        return text

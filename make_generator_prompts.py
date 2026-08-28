import os
from pathlib import Path

src_dir = Path("video_prompts")
dst_dir = Path("generator_prompts")
dst_dir.mkdir(exist_ok=True)

# Карта конвертации 1-в-1
mapping = {
    "negative.md": "negative_prompt.txt",
    "master.md": "master_prompt.txt",
    "scene_01.md": "scene_01_prompt.txt",
    "scene_02.md": "scene_02_prompt.txt",
    "scene_03.md": "scene_03_prompt.txt",
    "scene_04.md": "scene_04_prompt.txt",
    "scene_05.md": "scene_05_prompt.txt",
    "scene_06.md": "scene_06_prompt.txt",
    "final.md": "final_prompt.txt",
}

print("\n[*] Запуск сборки generator_prompts/...")
count = 0
for src_name, dst_name in mapping.items():
    src_file = src_dir / src_name
    dst_file = dst_dir / dst_name
    
    if src_file.exists():
        with open(src_file, "r", encoding="utf-8") as f:
            content = f.read().strip()
        with open(dst_file, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"[+] {src_name:<14} -> {dst_name}")
        count += 1
    else:
        print(f"[!] Файл не найден: {src_file}")

print(f"\n[OK] Собрано файлов: {count}/9")

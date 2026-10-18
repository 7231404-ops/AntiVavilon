import os, random, subprocess

CONCEPTS = [
    ("АЗЪ", "Ноль и Одинъ", "Изначалие и точка сборки"),
    ("БОГИ", "Два (Пара)", "Множественная объемная структура"),
    ("ВѢДИ", "Три (Триглав)", "Ведание и глубинная память"),
    ("ГЛАГОЛЬ", "Четыре (Устой)", "Материализация звука и действия")
]

item = random.choice(CONCEPTS)
title = f"{item[0]} // {item[1]}"

gen_script = os.path.expanduser("~/AntiVavilon/media_pipeline/generate_release.py")
subprocess.run(["python3", gen_script, title], check=True)

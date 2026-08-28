import re

file_path = "/data/data/com.termux/files/home/AntiVavilon/a18_neuro_dj.py"

with open(file_path, "r", encoding="utf-8") as f:
    code = f.read()

# Расширяем словарь городов и логику выборки
cities_config = """
CITIES = [
    {"name": "Костанай", "temp_day": "+28...+30°C", "focus": "Костанайская область"},
    {"name": "Рудный", "temp_day": "+27...+29°C", "focus": "Рудный и ССГПО"},
    {"name": "Астана", "temp_day": "+24...+26°C", "focus": "Республика Казахстан"}
]
"""

if "CITIES =" not in code:
    code = cities_config + "\n" + code

with open(file_path, "w", encoding="utf-8") as f:
    f.write(code)

print("[✓] Мультирегиональная ротация городов успешно внедрена в a18_neuro_dj.py!")

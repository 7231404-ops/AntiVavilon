import re
import csv
import sys
import os

input_data = sys.stdin.read() if not sys.stdin.isatty() else ""

if not input_data.strip():
    if len(sys.argv) > 1 and os.path.exists(sys.argv[1]):
        with open(sys.argv[1], "r", encoding="utf-8") as f:
            input_data = f.read()

if not input_data.strip() or "<вставьте сюда текст>" in input_data:
    print("[-] Нет данных для парсинга. Передайте сырой текст списка сотрудников.")
    sys.exit(1)

# Нормализуем пробелы и дефисы
text = input_data.replace('\r', '')

# Ищем блоки вида: ФИО - Должность - Подразделение \n Дата/Прочерк \n Данные ЭЦП
# Либо в одну строку
pattern = re.compile(
    r'([А-ЯЁӘҒҚҢӨҰҮҺІ][а-яёәғқңөұүһі]+(?:\s+[А-ЯЁӘҒҚҢӨҰҮҺІ][а-яёәғқңөұүһі\-]+){1,3})\s*-\s*'
    r'([^-\n]+?)\s*-\s*'
    r'(?:Топливный склад станции|ТС|станция)\s+([^-\n\d]+?)\s*'
    r'(?:[\n\r\s]+)'
    r'(\d{2}\.\d{2}\.\d{4}\s+\d{2}:\d{2}|-)',
    re.UNICODE
)

out_file = os.path.expanduser("~/AntiVavilon/data/ktz_fuel_stakeholders.csv")
file_exists = os.path.exists(out_file)

records = []
for match in pattern.finditer(text):
    fio = match.group(1).strip()
    position = match.group(2).strip()
    station = match.group(3).strip()
    dt = match.group(4).strip()
    status = "SIGNED" if dt != "-" else "PENDING"
    records.append([station, fio, position, dt, status])

if not records:
    # Запасной разбор построчно через дефисы
    lines = [l.strip() for l in text.split('\n') if l.strip()]
    i = 0
    while i < len(lines):
        line = lines[i]
        if ' - ' in line and any(k in line.lower() for k in ['склад', 'станци', 'раздатчик', 'сторож', 'начальник', 'бухгалтер', 'мастер']):
            parts = line.split(' - ')
            if len(parts) >= 3:
                fio = parts[0].strip()
                pos = parts[1].strip()
                st = parts[2].replace("Топливный склад станции", "").replace("Топливный склад", "").strip()
                dt = "-"
                if i + 1 < len(lines) and (lines[i+1].startswith("-") or re.match(r'\d{2}\.\d{2}\.\d{4}', lines[i+1])):
                    dt = lines[i+1].strip()
                    i += 1
                status = "SIGNED" if dt != "-" and not dt.startswith("-") else "PENDING"
                records.append([st, fio, pos, dt, status])
        i += 1

with open(out_file, "a" if file_exists else "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    if not file_exists or os.path.getsize(out_file) == 0:
        writer.writerow(["station", "full_name", "position", "signed_at", "status"])
    writer.writerows(records)

print(f"[+] Распознано и добавлено записей: {len(records)} в {out_file}")

import os
import csv
import json
from datetime import datetime
from db_client import get_db_connection

# Папки для работы по принципу порядка (Лада)
INPUT_DIR = "./ktz_data"
OUTPUT_DIR = "./ktz_reports"
os.makedirs(INPUT_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

def save_report_to_db(file_name, overburn, saving, report_data):
    """Записывает структурированный JSON-отчет прямо в PostgreSQL"""
    conn = get_db_connection()
    if not conn:
        print("[-] Не удалось записать отчет в базу данных: нет подключения.")
        return False
    try:
        cur = conn.cursor()
        query = """
            INSERT INTO fuel_reports (file_name, total_overburn, total_saving, raw_json)
            VALUES (%s, %s, %s, %s);
        """
        # Превращаем словарь в JSON-строку для pg8000
        json_str = json.dumps(report_data, ensure_ascii=False)
        cur.execute(query, (file_name, overburn, saving, json_str))
        conn.commit()
        print("[+] Отчет успешно сохранен в локальную базу данных 'antivavilon'!")
        return True
    except Exception as e:
        print(f"[-] Ошибка при записи отчета в БД: {e}")
        return False
    finally:
        conn.close()

def analyze_ktz_data():
    print("\n=== FUEL OS: АНАЛИЗ ПОКАЗАТЕЛЕЙ ЭКСПЛУАТАЦИИ ТЧ-14 ===")
    
    # Шаблон тестовых данных, если папка пуста
    sample_file = os.path.join(INPUT_DIR, "daily_raw_data.csv")
    if not os.listdir(INPUT_DIR):
        with open(sample_file, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Дата", "Локомотив", "Машинист", "Участок", "Вес_Поезда", "Пробег_км", "Расход_Факт_кг", "Расход_Норма_кг"])
            writer.writerow(["2026-07-17", "ТЭ33А-0120", "Ахметов Б.", "Костанай-Тобол", "4200", "100", "850", "800"])
            writer.writerow(["2026-07-17", "ТЭ33А-0085", "Иванов С.", "Костанай-Сарыколь", "3800", "120", "710", "720"])
            writer.writerow(["2026-07-17", "ТЭ33А-0142", "Петров К.", "Костанай-Тобол", "5100", "100", "1020", "950"])
        print(f"[!] Создан тестовый файл: {sample_file}. Поместите туда реальные CSV-выгрузки.")

    # Поиск файлов для обработки
    files = [f for f in os.listdir(INPUT_DIR) if f.endswith(".csv")]
    if not files:
        print("[-] Нет файлов для обработки в папке ktz_data.")
        return

    for file_name in files:
        filepath = os.path.join(INPUT_DIR, file_name)
        anomalies = []
        total_saving = 0
        total_overburn = 0
        
        with open(filepath, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                try:
                    fact = float(row["Расход_Факт_кг"])
                    norm = float(row["Расход_Норма_кг"])
                    diff = fact - norm
                    percent_diff = (diff / norm) * 100
                    
                    weight = float(row["Вес_Поезда"])
                    distance = float(row["Пробег_км"])
                    specific_energy = (fact * 100000) / (weight * distance) if (weight * distance) > 0 else 0
                    
                    record = {
                        "Локомотив": row["Локомотив"],
                        "Машинист": row["Машинист"],
                        "Участок": row["Участок"],
                        "Отклонение_кг": round(diff, 1),
                        "Отклонение_процент": round(percent_diff, 1),
                        "Удельный_расход": round(specific_energy, 2)
                    }
                    
                    if percent_diff > 5.0:
                        record["Статус"] = "🔴 ПЕРЕЖОГ"
                        anomalies.append(record)
                        total_overburn += diff
                    elif percent_diff < -2.0:
                        record["Статус"] = "🟢 ЭКОНОМИЯ"
                        total_saving += abs(diff)
                    else:
                        record["Статус"] = "⚪ В норме"
                except Exception as e:
                    print(f"[!] Ошибка обработки строки: {e}")
                    continue
        
        # Запись отчета в файл
        report_name = f"Report_TCH14_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        report_path = os.path.join(OUTPUT_DIR, report_name)
        
        report_data = {
            "Дата_анализа": str(datetime.now()),
            "Обработанный_файл": file_name,
            "Итого_пережог_кг": round(total_overburn, 1),
            "Итого_сэкономлено_кг": round(total_saving, 1),
            "Критические_инциденты": anomalies
        }
        
        with open(report_path, "w", encoding="utf-8") as rf:
            json.dump(report_data, rf, ensure_ascii=False, indent=4)
            
        print(f"[+] Отчет сформирован локально: {report_path}")
        print(f"    - Выявлено критических пережогов: {len(anomalies)}")
        print(f"    - Суммарный избыточный расход топлива: {round(total_overburn, 1)} кг")
        
        # Сохранение в PostgreSQL базу данных
        save_report_to_db(file_name, total_overburn, total_saving, report_data)

if __name__ == "__main__":
    analyze_ktz_data()

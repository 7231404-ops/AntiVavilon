#!/usr/bin/env python3
import sys
import csv

def filter_leads(input_file):
    writer = csv.writer(sys.stdout, quoting=csv.QUOTE_MINIMAL)
    with open(input_file, mode='r', encoding='utf-8', errors='ignore') as f:
        reader = csv.reader(f)
        for row in reader:
            if not row or len(row) < 6:
                continue
            
            # Проверка колонок: город (1), компания (3), должность (4), зарплата (5)
            full_line = " ".join(row)
            salary = row[5]
            
            # Исключаем рублевую зону, Дальний Восток РФ и розничный масс-маркет
            if "RUR" in salary or "Камчатский" in full_line or "Ноябрьск" in full_line or "DNS" in full_line:
                continue
            
            # Фильтруем только казахстанские офферы в тенге
            if "KZT" in salary:
                writer.writerow(row)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        filter_leads(sys.argv[1])

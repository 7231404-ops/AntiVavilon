import os
import sys
import sqlite3
import datetime
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

sys.path.append(str(Path(__file__).resolve().parent.parent))
from app.config_paths import Paths

DB_PATH = Paths.DB
OUTPUT_EXCEL = Paths.BASE / "b2b_report.xlsx"

def generate_excel():
    if not DB_PATH.exists():
        print(f"❌ Ошибка: База данных не найдена: {DB_PATH}")
        return

    # 1. Создание книги и листа
    wb = Workbook()
    ws = wb.active
    ws.title = "Воронка B2B"

    # 2. Настройка стилей
    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    header_font = Font(name="Arial", size=12, bold=True, color="FFFFFF")
    data_font = Font(name="Arial", size=11)
    align_center = Alignment(horizontal="center", vertical="center")
    align_left = Alignment(horizontal="left", vertical="center")
    
    thin_border = Border(left=Side(style='thin'), right=Side(style='thin'),
                         top=Side(style='thin'), bottom=Side(style='thin'))

    # 3. Заголовки столбцов
    headers = ["ID Сделки", "Клиент", "Продукт / Услуга", "Этап воронки", "Потенциал (₸)", "Следующий шаг"]
    ws.append(headers)

    for col_num, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_num)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = align_center
        cell.border = thin_border

    # 4. Извлечение данных из БД
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, client, product, stage, potential, next_step FROM pipeline WHERE stage NOT IN ('lost') ORDER BY potential DESC")
    rows = cursor.fetchall()
    
    total_potential = 0

    # 5. Заполнение данных
    for row_idx, row_data in enumerate(rows, start=2):
        ws.append(row_data)
        total_potential += float(row_data[4]) if row_data[4] else 0
        
        for col_idx in range(1, len(row_data) + 1):
            cell = ws.cell(row=row_idx, column=col_idx)
            cell.font = data_font
            cell.border = thin_border
            # Центрирование для ID, Этапа и Суммы
            if col_idx in (1, 4, 5):
                cell.alignment = align_center
            else:
                cell.alignment = align_left
            
            # Формат валюты для потенциала
            if col_idx == 5:
                cell.number_format = '#,##0.00 ₸'

    # 6. Строка Итогов
    final_row = len(rows) + 2
    ws.merge_cells(start_row=final_row, start_column=1, end_row=final_row, end_column=4)
    total_label = ws.cell(row=final_row, column=1, value="ИТОГО АКТИВНЫЙ ПОРТФЕЛЬ:")
    total_label.font = Font(bold=True)
    total_label.alignment = Alignment(horizontal="right")
    
    total_sum_cell = ws.cell(row=final_row, column=5, value=total_potential)
    total_sum_cell.font = Font(bold=True)
    total_sum_cell.number_format = '#,##0.00 ₸'
    total_sum_cell.alignment = align_center
    total_sum_cell.border = thin_border

    # 7. Автоматическая ширина столбцов
    column_widths = {'A': 10, 'B': 25, 'C': 35, 'D': 15, 'E': 20, 'F': 45}
    for col_letter, width in column_widths.items():
        ws.column_dimensions[col_letter].width = width

    # 8. Сохранение файла
    wb.save(OUTPUT_EXCEL)
    conn.close()
    
    date_str = datetime.datetime.now().strftime("%d.%m.%Y")
    print(f"✅ Excel-отчет успешно сгенерирован на дату {date_str}.")
    print(f"📂 Файл сохранен: {OUTPUT_EXCEL}")

if __name__ == "__main__":
    generate_excel()

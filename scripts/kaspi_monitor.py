#!/usr/bin/env python3
import os
import sqlite3
from datetime import datetime
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

DB_PATH = os.path.expanduser("~/AntiVavilon/data/kaspi_monitor.db")
EXCEL_FILE = os.path.expanduser("~/AntiVavilon/reports/kaspi_unit_economics.xlsx")

os.makedirs(os.path.dirname(EXCEL_FILE), exist_ok=True)

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()
cursor.execute("SELECT sku, title, cost_price, my_price, competitor_min_price, kaspi_fee_percent, delivery_cost, COALESCE(stock, 0) FROM products")
rows = cursor.fetchall()
conn.close()

wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Склад и Юнит-экономика"

header_fill = PatternFill(start_color="1F497D", end_color="1F497D", fill_type="solid")
header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
thin_border = Border(
    left=Side(style='thin', color='D9D9D9'),
    right=Side(style='thin', color='D9D9D9'),
    top=Side(style='thin', color='D9D9D9'),
    bottom=Side(style='thin', color='D9D9D9')
)

headers = [
    "Артикул (SKU)", "Наименование", "Остаток (шт)", "Себестоимость (₸)", 
    "Наша цена (₸)", "Мин. рынок (₸)", "Комиссия Kaspi (%)", "Доставка (₸)", 
    "Чистая/шт (₸)", "Маржа (%)", "Заморожено в себесе (₸)", "Ожидаемая прибыль (₸)"
]
ws.append(headers)

for col_num in range(1, len(headers) + 1):
    cell = ws.cell(row=1, column=col_num)
    cell.fill = header_fill
    cell.font = header_font
    cell.alignment = Alignment(horizontal="center", vertical="center")

row_idx = 2
for row in rows:
    sku, title, cost, my_price, comp_price, fee_pct, delivery, stock = row

    profit_formula = f"=E{row_idx}-D{row_idx}-(E{row_idx}*G{row_idx}/100)-H{row_idx}"
    margin_formula = f"=(I{row_idx}/E{row_idx})*100"
    frozen_formula = f"=C{row_idx}*D{row_idx}"
    total_profit_formula = f"=C{row_idx}*I{row_idx}"

    ws.append([
        sku, title, stock, cost, my_price, comp_price,
        fee_pct, delivery, profit_formula, margin_formula, frozen_formula, total_profit_formula
    ])

    for col_num in range(1, 13):
        c = ws.cell(row=row_idx, column=col_num)
        c.border = thin_border
        if col_num in [4, 5, 6, 8, 9, 11, 12]:
            c.number_format = '#,##0'
        elif col_num in [7, 10]:
            c.number_format = '0.0"%"'
        elif col_num == 3:
            c.number_format = '#,##0'

    row_idx += 1

for col in ws.columns:
    max_len = max(len(str(cell.value or '')) for cell in col)
    col_letter = col[0].column_letter
    ws.column_dimensions[col_letter].width = max(max_len + 3, 12)

wb.save(EXCEL_FILE)
print(f"✅ Excel-отчет со складом обновлен: {EXCEL_FILE}")

# -*- coding: utf-8 -*-
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

enterprises_data = [
    {"id": 55, "name": "ТОО СарыаркаАвтоПром"},
    {"id": 56, "name": "ТОО Костанайский Мелькомбинат"},
    {"id": 57, "name": "АО КТЖ - Грузовые перевозки (ЦУП)"},
    {"id": 58, "name": "Kazakhstan Paramount Engineering"},
    {"id": 59, "name": "ТОО Корпорация Сайман"},
    {"id": 60, "name": "СЭЗ Хоргос (Сухой порт)"},
    {"id": 61, "name": "АО Мангистаумунайгаз (РМЗ)"}
]

pipeline_data = [
    {"id": 1, "client": "ТЧ-20 Тобол", "product": "ТОБОЛ / Audit Growth OS", "stage": "pilot", "potential": 65000000.0, "next_step": "Подготовить короткое КП и письмо"},
    {"id": 2, "client": "Топливный склад Костанай", "product": "Паспорт безопасности", "stage": "proposal", "potential": 0.0, "next_step": "КП по ГСМ и 1С отправлено. Ожидание решения по..."},
    {"id": 3, "client": "Казнефть", "product": "Маркетинговый бот", "stage": "lead", "potential": 0.0, "next_step": "Подготовить пакет по боту и маркетингу"},
    {"id": 4, "client": "Audit Growth OS — промышленность", "product": "Growth OS Пром", "stage": "idea", "potential": 0.0, "next_step": "Сформировать список 10 предприятий"},
    {"id": 5, "client": "ТОО Костанай-Транс", "product": "A18. SYSTEMS / Оптимизация Логистики", "stage": "lead", "potential": 15000000.0, "next_step": "Подготовить презентацию по оптимизации маршрутов..."}
]

wb = openpyxl.Workbook()

# Лист 1: Воронка Продаж
ws_pipe = wb.active
ws_pipe.title = "Воронка Продаж (Pipeline)"
ws_pipe.views.sheetView[0].showGridLines = True

# Лист 2: Стратегические Предприятия
ws_ent = wb.create_sheet(title="Стратегические Предприятия")
ws_ent.views.sheetView[0].showGridLines = True

# Определение стилей контура
font_title = Font(name="Arial", size=16, bold=True, color="1A3A2A")
font_header = Font(name="Arial", size=11, bold=True, color="FFFFFF")
font_data = Font(name="Arial", size=10)
font_total = Font(name="Arial", size=11, bold=True, color="1A3A2A")

fill_header = PatternFill(start_color="1A3A2A", end_color="1A3A2A", fill_type="solid")
fill_zebra = PatternFill(start_color="F4F7F6", end_color="F4F7F6", fill_type="solid")
fill_accent = PatternFill(start_color="E2ECE9", end_color="E2ECE9", fill_type="solid")

thin_border = Border(
    left=Side(style='thin', color='CCDAD4'), right=Side(style='thin', color='CCDAD4'),
    top=Side(style='thin', color='CCDAD4'), bottom=Side(style='thin', color='CCDAD4')
)
total_border = Border(top=Side(style='thin', color='1A3A2A'), bottom=Side(style='double', color='1A3A2A'))

# Заполнение Листа 1: Воронка
ws_pipe["A1"] = "📊 Сводный Пульт Монетизации Контура А18"
ws_pipe["A1"].font = font_title
ws_pipe.row_dimensions[1].height = 25

headers_pipe = ["ID Сделки", "Контрагент / Клиент", "Продукт / Решение", "Этап Воронки", "Потенциал (KZT)", "Следующий Шаг Действия"]
for col, h in enumerate(headers_pipe, 1):
    cell = ws_pipe.cell(row=3, column=col, value=h)
    cell.font = font_header
    cell.fill = fill_header
    cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
ws_pipe.row_dimensions[3].height = 28

current_row = 4
for item in pipeline_data:
    row_values = [item["id"], item["client"], item["product"], item["stage"], item["potential"], item["next_step"]]
    for c_idx, val in enumerate(row_values, 1):
        cell = ws_pipe.cell(row=current_row, column=c_idx, value=val)
        cell.font = font_data
        cell.border = thin_border
        if c_idx in [1, 4]:
            cell.alignment = Alignment(horizontal="center")
        if c_idx == 5:
            cell.number_format = '#,##0.00'
            cell.alignment = Alignment(horizontal="right")
        if current_row % 2 == 0:
            cell.fill = fill_zebra
    ws_pipe.row_dimensions[current_row].height = 20
    current_row += 1

# Итоговая строка
ws_pipe.cell(row=current_row, column=4, value="ОБЩИЙ ПОТЕНЦИАЛ:").font = font_total
ws_pipe.cell(row=current_row, column=4).alignment = Alignment(horizontal="right")
tot_cell = ws_pipe.cell(row=current_row, column=5, value=f"=SUM(E4:E{current_row-1})")
tot_cell.font = font_total
tot_cell.number_format = '#,##0.00'
tot_cell.border = total_border
tot_cell.fill = fill_accent

# Заполнение Листа 2: Предприятия
ws_ent["A1"] = "🏢 Реестр Стратегических Предприятий (Mustang Depot)"
ws_ent["A1"].font = font_title
ws_ent.row_dimensions[1].height = 25

headers_ent = ["ID Объекта", "Наименование Производственного Комплекса"]
for col, h in enumerate(headers_ent, 1):
    cell = ws_ent.cell(row=3, column=col, value=h)
    cell.font = font_header
    cell.fill = fill_header
    cell.alignment = Alignment(horizontal="center", vertical="center")
ws_ent.row_dimensions[3].height = 28

current_row_ent = 4
for item in enterprises_data:
    row_values = [item["id"], item["name"]]
    for c_idx, val in enumerate(row_values, 1):
        cell = ws_ent.cell(row=current_row_ent, column=c_idx, value=val)
        cell.font = font_data
        cell.border = thin_border
        if c_idx == 1:
            cell.alignment = Alignment(horizontal="center")
        if current_row_ent % 2 == 0:
            cell.fill = fill_zebra
    ws_ent.row_dimensions[current_row_ent].height = 20
    current_row_ent += 1

# Фиксация геометрии колонок
ws_pipe.column_dimensions['A'].width = 12
ws_pipe.column_dimensions['B'].width = 32
ws_pipe.column_dimensions['C'].width = 38
ws_pipe.column_dimensions['D'].width = 15
ws_pipe.column_dimensions['E'].width = 22
ws_pipe.column_dimensions['F'].width = 48

ws_ent.column_dimensions['A'].width = 15
ws_ent.column_dimensions['B'].width = 48

wb.save("a18_mustang_pipeline.xlsx")
print("🟢 Легковесный скрипт отработал. Excel-книга a18_mustang_pipeline.xlsx сгенерирована без pandas.")

#!/usr/bin/env python3
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from backup_db import create_backup
from database import connect

ROOT = Path(__file__).resolve().parents[1]
REPORT_DIR = ROOT / "reports"

NAVY = "17365D"
BLUE = "2F75B5"
LIGHT_BLUE = "D9EAF7"
GREEN = "C6EFCE"
YELLOW = "FFF2CC"
RED = "F4CCCC"
GRAY = "E7E6E6"
WHITE = "FFFFFF"

THIN = Side(style="thin", color="B7B7B7")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

def fetch_data():
    with connect() as conn:
        acts = conn.execute(
            """
            SELECT id, act_number, act_date, operation_type,
                   counterparty, product, quantity, unit,
                   amount, status, notes, created_at, updated_at
            FROM acts
            ORDER BY act_date DESC, id DESC
            """
        ).fetchall()

        summary = conn.execute(
            """
            SELECT
                COUNT(*) AS total,
                SUM(CASE WHEN status = 'active' THEN 1 ELSE 0 END)
                    AS active,
                SUM(CASE WHEN status = 'closed' THEN 1 ELSE 0 END)
                    AS closed,
                SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END)
                    AS cancelled,
                SUM(CASE WHEN status IN ('active', 'closed')
                         THEN quantity ELSE 0 END)
                    AS valid_quantity,
                SUM(CASE WHEN status IN ('active', 'closed')
                         THEN amount ELSE 0 END)
                    AS valid_amount
            FROM acts
            """
        ).fetchone()

    return acts, summary

def style_title(sheet, title, end_column):
    sheet.merge_cells(
        start_row=1,
        start_column=1,
        end_row=1,
        end_column=end_column,
    )
    cell = sheet.cell(1, 1, title)
    cell.font = Font(
        name="Arial",
        size=16,
        bold=True,
        color=WHITE,
    )
    cell.fill = PatternFill("solid", fgColor=NAVY)
    cell.alignment = Alignment(
        horizontal="center",
        vertical="center",
    )
    sheet.row_dimensions[1].height = 28

def build_summary(workbook, summary, generated_at):
    sheet = workbook.active
    sheet.title = "Сводка"

    style_title(
        sheet,
        "MUSTANG CORE — СВОДКА ПО АКТАМ",
        4,
    )

    sheet["A3"] = "Отчёт сформирован"
    sheet["B3"] = generated_at.isoformat(
        timespec="seconds"
    )
    sheet["A4"] = "Часовой пояс отчёта"
    sheet["B4"] = generated_at.astimezone().tzname() or "локальный"

    metrics = [
        ("Всего актов", summary["total"] or 0),
        ("Активных", summary["active"] or 0),
        ("Закрытых", summary["closed"] or 0),
        ("Аннулированных", summary["cancelled"] or 0),
        (
            "Количество по действующим актам",
            summary["valid_quantity"] or 0,
        ),
        (
            "Сумма по действующим актам, тг",
            summary["valid_amount"] or 0,
        ),
    ]

    sheet["A6"] = "Показатель"
    sheet["B6"] = "Значение"

    for cell in sheet[6][:2]:
        cell.font = Font(
            name="Arial",
            bold=True,
            color=WHITE,
        )
        cell.fill = PatternFill("solid", fgColor=BLUE)
        cell.alignment = Alignment(horizontal="center")
        cell.border = BORDER

    for row_number, (label, value) in enumerate(metrics, start=7):
        sheet.cell(row_number, 1, label)
        sheet.cell(row_number, 2, value)

        for column in range(1, 3):
            cell = sheet.cell(row_number, column)
            cell.font = Font(name="Arial", size=11)
            cell.border = BORDER

        sheet.cell(row_number, 2).number_format = '#,##0.00'

    sheet.column_dimensions["A"].width = 40
    sheet.column_dimensions["B"].width = 25
    sheet.column_dimensions["C"].width = 4
    sheet.column_dimensions["D"].width = 4
    sheet.freeze_panes = "A6"

def build_journal(workbook, acts):
    sheet = workbook.create_sheet("Журнал актов")

    headers = [
        "ID",
        "Номер акта",
        "Дата",
        "Операция",
        "Контрагент",
        "Продукт/ГСМ",
        "Количество",
        "Ед.",
        "Сумма, тг",
        "Статус",
        "Примечание",
        "Создано, UTC",
        "Обновлено, UTC",
    ]

    style_title(
        sheet,
        "MUSTANG CORE — ЖУРНАЛ АКТОВ",
        len(headers),
    )

    for column, header in enumerate(headers, start=1):
        cell = sheet.cell(3, column, header)
        cell.font = Font(
            name="Arial",
            bold=True,
            color=WHITE,
        )
        cell.fill = PatternFill("solid", fgColor=BLUE)
        cell.alignment = Alignment(
            horizontal="center",
            vertical="center",
            wrap_text=True,
        )
        cell.border = BORDER

    status_fills = {
        "draft": YELLOW,
        "active": GREEN,
        "closed": LIGHT_BLUE,
        "cancelled": RED,
    }

    for row_number, act in enumerate(acts, start=4):
        values = [
            act["id"],
            act["act_number"],
            act["act_date"],
            act["operation_type"],
            act["counterparty"],
            act["product"],
            act["quantity"],
            act["unit"],
            act["amount"],
            act["status"],
            act["notes"],
            act["created_at"],
            act["updated_at"],
        ]

        for column, value in enumerate(values, start=1):
            cell = sheet.cell(row_number, column, value)
            cell.font = Font(name="Arial", size=10)
            cell.border = BORDER
            cell.alignment = Alignment(
                vertical="top",
                wrap_text=column in (5, 6, 11),
            )

        sheet.cell(row_number, 7).number_format = '#,##0.000'
        sheet.cell(row_number, 9).number_format = '#,##0.00'

        fill_color = status_fills.get(act["status"], GRAY)
        status_cell = sheet.cell(row_number, 10)
        status_cell.fill = PatternFill(
            "solid",
            fgColor=fill_color,
        )
        status_cell.font = Font(
            name="Arial",
            size=10,
            bold=True,
        )

    last_row = max(3, len(acts) + 3)
    sheet.auto_filter.ref = f"A3:M{last_row}"
    sheet.freeze_panes = "A4"
    sheet.sheet_view.showGridLines = False

    widths = [8, 18, 13, 18, 24, 22, 14, 9, 16, 14, 35, 21, 21]
    for index, width in enumerate(widths, start=1):
        sheet.column_dimensions[
            get_column_letter(index)
        ].width = width

    sheet.page_setup.orientation = "landscape"
    sheet.page_setup.fitToWidth = 1
    sheet.page_margins.left = 0.25
    sheet.page_margins.right = 0.25
    sheet.print_title_rows = "1:3"
    sheet.print_area = f"A1:M{last_row}"

def export():
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    acts, summary = fetch_data()
    generated_at = datetime.now().astimezone()

    filename = (
        "Mustang_acts_"
        + generated_at.strftime("%Y%m%d_%H%M%S")
        + ".xlsx"
    )
    output = REPORT_DIR / filename

    workbook = Workbook()
    build_summary(workbook, summary, generated_at)
    build_journal(workbook, acts)
    workbook.save(output)

    check = load_workbook(output, read_only=True)
    sheets = check.sheetnames
    check.close()

    if sheets != ["Сводка", "Журнал актов"]:
        output.unlink(missing_ok=True)
        raise SystemExit("❌ Проверка XLSX не пройдена")

    with connect() as conn:
        conn.execute(
            """
            INSERT INTO event_log (
                event_type,
                entity_type,
                details
            )
            VALUES ('report_generated', 'xlsx', ?)
            """,
            (filename,),
        )

    print("✅ XLSX-отчёт создан")
    print(f"Файл: {output}")
    print(f"Листы: {', '.join(sheets)}")
    print(f"Строк в журнале: {len(acts)}")
    print(f"Размер: {output.stat().st_size} bytes")

    create_backup()

if __name__ == "__main__":
    export()

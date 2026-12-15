"""Build a plain, formula-driven Excel workbook with preview-ready cached values."""

from pathlib import Path
import posixpath
import sqlite3
import sys
import xml.etree.ElementTree as ET
import zipfile

import numpy as np
import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Alignment, Border, Font, Side
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "outputs" / "credit_risk.sqlite"
OUTPUT = ROOT / "excel" / "credit_risk_analysis.xlsx"
AGE_BANDS = ["Under 30", "30-39", "40-49", "50-59", "60+"]
LIMIT_BANDS = ["Under NT$50k", "NT$50k-99k", "NT$100k-199k", "NT$200k+"]
MONTHS = [("Apr 2005", "bill_amt6", "pay_amt6"), ("May 2005", "bill_amt5", "pay_amt5"),
          ("Jun 2005", "bill_amt4", "pay_amt4"), ("Jul 2005", "bill_amt3", "pay_amt3"),
          ("Aug 2005", "bill_amt2", "pay_amt2"), ("Sep 2005", "bill_amt1", "pay_amt1")]
FONT = "Helvetica Neue"


def read_data():
    if not DB.exists():
        sys.path.insert(0, str(ROOT))
        from scripts.build_sqlite import build_database
        build_database(DB)
    with sqlite3.connect(DB) as conn:
        return pd.read_sql_query("SELECT * FROM customers ORDER BY record_id", conn)


def bands(frame):
    age = pd.cut(frame.age, [-np.inf, 30, 40, 50, 60, np.inf], labels=AGE_BANDS, right=False).astype(str)
    limit = pd.cut(frame.limit_bal, [-np.inf, 50000, 100000, 200000, np.inf], labels=LIMIT_BANDS, right=False).astype(str)
    return age, limit


def grouped(frame, key):
    return frame.groupby(key, observed=False).default_flag.agg(accounts="size", defaults="sum", rate="mean")


def set_title(ws, title, last_col):
    ws["B2"] = title
    ws["B2"].font = Font(name=FONT, size=14, bold=True)
    ws["B3"] = ws.title
    ws["B3"].font = Font(name=FONT, size=10, italic=True)
    for col in range(2, last_col + 1):
        ws.cell(2, col).border = Border(bottom=Side(style="thin", color="000000"))
    ws.column_dimensions["A"].width = 2.65
    ws.sheet_view.showGridLines = False
    ws.sheet_view.zoomScale = 90
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.sheet_properties.pageSetUpPr.fitToPage = True


def header(ws, row, left, right):
    for col in range(left, right + 1):
        cell = ws.cell(row, col)
        cell.font = Font(name=FONT, size=10, bold=True)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = Border(bottom=Side(style="thin", color="000000"))
    ws.row_dimensions[row].height = 24


def body(ws, first, last, left, right):
    for row in ws.iter_rows(min_row=first, max_row=last, min_col=left, max_col=right):
        for cell in row:
            cell.font = Font(name=FONT, size=10, color="000000")
            cell.alignment = Alignment(vertical="center")
        ws.row_dimensions[row[0].row].height = 14


def apply_chart_gray(chart, shades):
    chart.style = 2
    for i, series in enumerate(chart.series):
        shade = shades[i % len(shades)]
        series.graphicalProperties.solidFill = shade
        series.graphicalProperties.line.solidFill = shade


def create_workbook(data, output=OUTPUT):
    ages, limits = bands(data)
    data = data.copy()
    data["age_band"] = ages
    data["credit_limit_band"] = limits
    wb = Workbook()
    summary = wb.active
    summary.title = "Summary"
    set_title(summary, "Credit risk analysis", 14)
    summary["B5"] = "Observed next-month default rates. Segment results use held-out accounts only."

    sections = [("Default rate by held-out K-means segment", ["Segment", "Test accounts", "Defaults", "Default rate"], range(8, 12)),
                ("Default rate by age band", ["Age band", "Accounts", "Defaults", "Default rate"], range(17, 22)),
                ("Default rate by credit-limit band", ["Credit-limit band", "Accounts", "Defaults", "Default rate"], range(27, 31))]
    for title, labels, rows in sections:
        r = rows.start - 2
        summary.cell(r, 2, title).font = Font(name=FONT, size=10, bold=True)
        for col, label in enumerate(labels, start=2):
            summary.cell(r + 1, col, label)
        header(summary, r + 1, 2, 5)
        for row in rows:
            summary.cell(row, 2, row - rows.start if rows.start == 8 else "")
    for row, band in zip(range(17, 22), AGE_BANDS):
        summary.cell(row, 2, band)
    for row, band in zip(range(27, 31), LIMIT_BANDS):
        summary.cell(row, 2, band)
    for row in range(8, 12):
        summary.cell(row, 3, f"=COUNTIFS(tblClean[is_test],1,tblClean[segment],$B{row})")
        summary.cell(row, 4, f"=SUMIFS(tblClean[default_flag],tblClean[is_test],1,tblClean[segment],$B{row})")
        summary.cell(row, 5, f"=IFERROR(AVERAGEIFS(tblClean[default_flag],tblClean[is_test],1,tblClean[segment],$B{row}),0)")
    for row in range(17, 22):
        summary.cell(row, 3, f"=COUNTIFS(tblClean[age_band],$B{row})")
        summary.cell(row, 4, f"=SUMIFS(tblClean[default_flag],tblClean[age_band],$B{row})")
        summary.cell(row, 5, f"=AVERAGEIFS(tblClean[default_flag],tblClean[age_band],$B{row})")
    for row in range(27, 31):
        summary.cell(row, 3, f"=COUNTIFS(tblClean[credit_limit_band],$B{row})")
        summary.cell(row, 4, f"=SUMIFS(tblClean[default_flag],tblClean[credit_limit_band],$B{row})")
        summary.cell(row, 5, f"=AVERAGEIFS(tblClean[default_flag],tblClean[credit_limit_band],$B{row})")
    for row in list(range(8, 12)) + list(range(17, 22)) + list(range(27, 31)):
        summary.cell(row, 5).number_format = "0.00%"
    body(summary, 8, 11, 2, 5)
    body(summary, 17, 21, 2, 5)
    body(summary, 27, 30, 2, 5)
    for col, width in {"B": 29, "C": 17, "D": 15, "E": 16, "F": 3}.items():
        summary.column_dimensions[col].width = width

    for data_col, start, end, max_rate, title, category in [
        (5, 7, 11, .7, "Observed default rate by segment", (8, 11, "Held-out segment")),
        (5, 16, 21, .4, "Observed default rate by age band", (17, 21, "Age band")),
    ]:
        chart = BarChart()
        chart.type = "col"
        chart.title = title
        chart.y_axis.title = "Default rate"
        chart.y_axis.numFmt = "0%"
        chart.y_axis.scaling.min = 0
        chart.y_axis.scaling.max = max_rate
        chart.x_axis.title = category[2]
        chart.add_data(Reference(summary, min_col=data_col, min_row=start, max_row=end), titles_from_data=True)
        chart.set_categories(Reference(summary, min_col=2, min_row=category[0], max_row=category[1]))
        chart.legend = None
        chart.height, chart.width = 8, 16
        apply_chart_gray(chart, ["404040"])
        summary.add_chart(chart, "G6" if start == 7 else "G22")

    monthly = wb.create_sheet("Monthly Trends")
    set_title(monthly, "Monthly statement trends", 13)
    monthly["B5"] = "Average billed and paid amounts from the cleaned cohort, in New Taiwan dollars (NT$)."
    for col, label in enumerate(["Month", "Average bill (NT$)", "Avg. payment (NT$)"], 2):
        monthly.cell(7, col, label)
    header(monthly, 7, 2, 4)
    for row, (month, bill, payment) in enumerate(MONTHS, 8):
        monthly.cell(row, 2, month)
        monthly.cell(row, 3, f"=AVERAGE(tblClean[{bill}])")
        monthly.cell(row, 4, f"=AVERAGE(tblClean[{payment}])")
        monthly.cell(row, 3).number_format = '"NT$"#,##0.00'
        monthly.cell(row, 4).number_format = '"NT$"#,##0.00'
    body(monthly, 8, 13, 2, 4)
    for col, width in {"B": 16, "C": 22, "D": 23}.items():
        monthly.column_dimensions[col].width = width
    trend = LineChart()
    trend.title = "Average bill and payment by statement month"
    trend.y_axis.title = "New Taiwan dollars (NT$)"
    trend.y_axis.numFmt = '"NT$"#,##0'
    trend.y_axis.scaling.min = 0
    trend.x_axis.title = "Statement month"
    trend.add_data(Reference(monthly, min_col=3, max_col=4, min_row=7, max_row=13), titles_from_data=True)
    trend.set_categories(Reference(monthly, min_col=2, min_row=8, max_row=13))
    trend.height, trend.width = 10, 19
    trend.legend.position = "t"
    apply_chart_gray(trend, ["000000", "808080"])
    monthly.add_chart(trend, "F6")

    clean = wb.create_sheet("Cleaned Data")
    fields = list(data.columns)
    set_title(clean, "Cleaned credit-card client data", len(fields) + 1)
    clean["B5"] = "Source"
    clean["C5"] = "UCI Default of Credit Card Clients (ID 350), CC BY 4.0"
    clean["C5"].hyperlink = "https://archive.ics.uci.edu/dataset/350/default%2Bof%2Bcredit%2Bcard%2Bclients"
    headers = fields.copy()
    headers[-2:] = ["age_band", "credit_limit_band"]
    for col, label in enumerate(headers, 2):
        clean.cell(8, col, label)
    header(clean, 8, 2, len(headers) + 1)
    for row_num, row in enumerate(data.itertuples(index=False, name=None), 9):
        for col, value in enumerate(row[:-2], 2):
            clean.cell(row_num, col, None if pd.isna(value) else value.item() if isinstance(value, np.generic) else value)
        age_col = get_column_letter(2 + fields.index("age"))
        limit_col = get_column_letter(2 + fields.index("limit_bal"))
        clean.cell(row_num, len(headers), f'=IF({age_col}{row_num}<30,"Under 30",IF({age_col}{row_num}<40,"30-39",IF({age_col}{row_num}<50,"40-49",IF({age_col}{row_num}<60,"50-59","60+"))))')
        clean.cell(row_num, len(headers) + 1, f'=IF({limit_col}{row_num}<50000,"Under NT$50k",IF({limit_col}{row_num}<100000,"NT$50k-99k",IF({limit_col}{row_num}<200000,"NT$100k-199k","NT$200k+")))')
    last_row, last_col = 8 + len(data), len(headers) + 1
    table = Table(displayName="tblClean", ref=f"B8:{get_column_letter(last_col)}{last_row}")
    table.tableStyleInfo = TableStyleInfo(name="TableStyleLight1", showFirstColumn=False,
        showLastColumn=False, showRowStripes=False, showColumnStripes=False)
    clean.add_table(table)
    clean.freeze_panes = "B9"
    clean.column_dimensions["A"].width = 2.65
    for col, field in enumerate(headers, 2):
        clean.column_dimensions[get_column_letter(col)].width = min(max(12, len(field) + 2), 24)
    wb.calculation.calcMode = "auto"
    wb.calculation.fullCalcOnLoad = True
    wb.calculation.forceFullCalc = True
    wb._named_styles[0].font = Font(name=FONT, size=10)
    output.parent.mkdir(parents=True, exist_ok=True)
    wb.save(output)
    return output


def patch_caches(path, data):
    """Embed cached formula results while retaining editable formulas."""
    ages, limits = bands(data)
    cache = {"Summary": {}, "Monthly Trends": {}, "Cleaned Data": {}}
    test = data.loc[data.is_test.eq(1)]
    groups = [(grouped(test, "segment"), range(8, 12), list(range(4))),
              (grouped(data.assign(age_band=ages), "age_band"), range(17, 22), AGE_BANDS),
              (grouped(data.assign(credit_limit_band=limits), "credit_limit_band"), range(27, 31), LIMIT_BANDS)]
    for frame, rows, keys in groups:
        for row, key in zip(rows, keys):
            counts = frame.loc[key]
            for col, val in zip("CDE", [int(counts.accounts), int(counts.defaults), float(counts.rate)]):
                cache["Summary"][f"{col}{row}"] = val
    for row, (_, bill, payment) in zip(range(8, 14), MONTHS):
        cache["Monthly Trends"][f"C{row}"] = float(data[bill].mean())
        cache["Monthly Trends"][f"D{row}"] = float(data[payment].mean())
    for row, (age, limit) in enumerate(zip(ages, limits), 9):
        cache["Cleaned Data"][f"AH{row}"] = age
        cache["Cleaned Data"][f"AI{row}"] = limit

    m = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
    r = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    p = "http://schemas.openxmlformats.org/package/2006/relationships"
    temp = Path(path).with_suffix(".tmp.xlsx")
    with zipfile.ZipFile(path) as src:
        workbook = ET.fromstring(src.read("xl/workbook.xml"))
        rels = ET.fromstring(src.read("xl/_rels/workbook.xml.rels"))
        targets = {x.get("Id"): x.get("Target") for x in rels.findall(f"{{{p}}}Relationship")}
        parts = {}
        for sheet in workbook.findall(f"{{{m}}}sheets/{{{m}}}sheet"):
            target = targets[sheet.get(f"{{{r}}}id")].lstrip("/")
            parts[sheet.get("name")] = target if target.startswith("xl/") else posixpath.join("xl", target)
        replacements = {}
        for name, values in cache.items():
            root = ET.fromstring(src.read(parts[name]))
            for cell in root.iter(f"{{{m}}}c"):
                value = values.get(cell.get("r"))
                if value is None:
                    continue
                formula = cell.find(f"{{{m}}}f")
                if formula is None:
                    raise ValueError(f"Missing formula in {name}!{cell.get('r')}")
                val = cell.find(f"{{{m}}}v")
                if val is None:
                    val = ET.SubElement(cell, f"{{{m}}}v")
                cell.set("t", "str" if isinstance(value, str) else "n")
                val.text = str(value) if isinstance(value, str) else format(value, ".15g")
            replacements[parts[name]] = ET.tostring(root, encoding="utf-8", xml_declaration=True)
        with zipfile.ZipFile(temp, "w") as dst:
            for item in src.infolist():
                dst.writestr(item, replacements.get(item.filename, src.read(item.filename)))
    temp.replace(path)


def verify(path, data):
    wb = load_workbook(path, data_only=True, read_only=True)
    summary, monthly, clean = wb["Summary"], wb["Monthly Trends"], wb["Cleaned Data"]
    if clean.max_row != len(data) + 8:
        raise AssertionError("Cleaned row count differs from the SQLite source")
    for table, rows, labels in [(grouped(data[data.is_test.eq(1)], "segment"), range(8, 12), range(4)),
                                (grouped(data.assign(age_band=bands(data)[0]), "age_band"), range(17, 22), AGE_BANDS),
                                (grouped(data.assign(credit_limit_band=bands(data)[1]), "credit_limit_band"), range(27, 31), LIMIT_BANDS)]:
        for row, label in zip(rows, labels):
            ref = table.loc[label]
            got = [summary.cell(row, col).value for col in range(3, 6)]
            if not np.allclose(got, [ref.accounts, ref.defaults, ref.rate]):
                raise AssertionError(f"Summary mismatch at row {row}: {got}")
    for row, (_, bill, payment) in zip(range(8, 14), MONTHS):
        if not np.allclose([monthly.cell(row, 3).value, monthly.cell(row, 4).value],
                           [data[bill].mean(), data[payment].mean()], atol=.01):
            raise AssertionError(f"Monthly summary mismatch at row {row}")
    if clean["AH9"].value is None or clean["AI9"].value is None:
        raise AssertionError("Cached feature bands are missing")
    wb.close()
    return len(data)


def main():
    data = read_data()
    path = create_workbook(data)
    patch_caches(path, data)
    rows = verify(path, data)
    print(f"Workbook created: {path}")
    print("It contains three formula summaries, a cleaned data table, and three grayscale charts.")
    print(f"Embedded formula values verified against pandas for {rows:,} cleaned accounts.")


if __name__ == "__main__":
    main()
